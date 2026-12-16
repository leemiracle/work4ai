# Page: Overview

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

# Page: Architecture Overview

# Architecture Overview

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
- [website/src/page/index.tsx](website/src/page/index.tsx)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Qwen Code documentation website's architecture. It explains the high-level technical decisions, framework structure, and how the major system components interact to produce a static, multi-language documentation site.

This page focuses on the **structural architecture** including the Next.js App Router, Nextra integration, and static generation approach. For detailed information about:
- Styling implementation and theme systems, see [Styling and Theming System](#3)
- Multi-language content routing and MDX processing, see [Multi-Language Content System](#4)
- Individual React components, see [Component Library](#5)
- Build pipelines and CI/CD workflows, see [Build and Deployment](#6)

---

## Technology Stack

The Qwen Code documentation website is built on a modern static site generation stack optimized for documentation. The core technologies are:

| Technology | Version | Purpose |
|------------|---------|---------|
| Next.js | ^14.0.0 | React framework with App Router for routing and SSG |
| Nextra | ^4.3.0 | Documentation framework built on Next.js |
| nextra-theme-docs | ^4.3.0 | Pre-built documentation theme with sidebar, search, etc. |
| React | ^18.0.0 | UI component library |
| TypeScript | ^5.0.0 | Type-safe development |
| Tailwind CSS | ^4.1.10 | Utility-first CSS framework |
| Pagefind | ^1.4.0 | Post-build search index generator |

The architecture leverages **static site generation (SSG)** exclusively—there is no server-side rendering or client-side routing at runtime. The entire site is pre-rendered to static HTML/CSS/JS files during the build process and deployed to GitHub Pages.

**Sources:** [website/package.json:1-67](), [website/next.config.mjs:1-32]()

---

## Application Architecture

### Next.js App Router Structure

The application uses Next.js 14's App Router (`app/` directory) for file-based routing. The routing structure follows this hierarchy:

```
app/
├── layout.tsx           # Root layout (global setup)
├── page.tsx            # Root page (landing page redirect)
└── [lang]/             # Language-specific routes
    ├── layout.tsx      # LanguageLayout component
    └── [[...mdxPath]]/ # Catch-all route for MDX pages
        ├── page.jsx    # MDX page renderer
        └── index.css   # Page-specific styles
```

The `[lang]` dynamic segment handles language routing for six supported locales: `en`, `zh`, `de`, `fr`, `ru`, `ja`. The `[[...mdxPath]]` catch-all route handles all documentation pages, where each MDX file in the content directory maps to a URL path.

**Sources:** [website/app/[lang]/layout.tsx:1-90](), [website/app/[lang]/[[...mdxPath]]/page.jsx:1-40]()

### Nextra Integration Architecture

```mermaid
graph TB
    NextConfig["next.config.mjs<br/>withNextra()"]
    NextraCore["nextra package<br/>Core framework"]
    NextraTheme["nextra-theme-docs<br/>Documentation theme"]
    
    NextConfig -->|"configures"| NextraCore
    NextConfig -->|"latex: true<br/>search.codeblocks: false<br/>contentDirBasePath: /"| NextraCore
    
    NextraCore -->|"provides"| GetPageMap["getPageMap()<br/>Navigation structure"]
    NextraCore -->|"provides"| ImportPage["importPage()<br/>MDX loader"]
    NextraCore -->|"provides"| GenStaticParams["generateStaticParamsFor()<br/>Route generation"]
    
    NextraTheme -->|"provides"| Layout["Layout component"]
    NextraTheme -->|"provides"| Navbar["Navbar component"]
    NextraTheme -->|"provides"| Head["Head component"]
    
    LanguageLayout["LanguageLayout<br/>app/[lang]/layout.tsx"]
    PageComponent["Page component<br/>app/[lang]/[[...mdxPath]]/page.jsx"]
    
    GetPageMap -->|"fetches navigation"| LanguageLayout
    ImportPage -->|"loads MDX content"| PageComponent
    GenStaticParams -->|"generates routes"| PageComponent
    
    Layout -->|"renders documentation"| LanguageLayout
    Navbar -->|"renders navigation"| LanguageLayout
    Head -->|"manages metadata"| LanguageLayout
```

**Nextra Configuration:**

The Nextra framework is configured in [website/next.config.mjs:1-11]() with the `withNextra()` wrapper:

- `latex: true` - Enables LaTeX math rendering support
- `search.codeblocks: false` - Excludes code blocks from search indexing
- `contentDirBasePath: "/"` - Sets content directory at repository root
- `unstable_shouldAddLocaleToLinks: true` - Adds locale prefix to internal links

Nextra provides three core functions used throughout the application:

1. **`getPageMap()`** - Returns navigation structure from `_meta.ts` files
2. **`importPage()`** - Dynamically imports MDX content with metadata and TOC
3. **`generateStaticParamsFor()`** - Generates all page routes for static generation

**Sources:** [website/next.config.mjs:3-10](), [website/app/[lang]/layout.tsx:1-90](), [website/app/[lang]/[[...mdxPath]]/page.jsx:1-40]()

---

## Routing and Page Generation

### File-Based Routing Flow

```mermaid
graph LR
    Request["HTTP Request<br/>/en/cli/commands"]
    
    NextRouter["Next.js Router<br/>App Router"]
    LangParam["Extract [lang]<br/>lang = 'en'"]
    PathParam["Extract [[...mdxPath]]<br/>mdxPath = ['cli', 'commands']"]
    
    GetPageMap["getPageMap('/${lang}')<br/>Fetch navigation metadata"]
    ImportPage["importPage(mdxPath, lang)<br/>Load MDX file"]
    
    MetaFiles["_meta.ts files<br/>content/en/_meta.ts<br/>content/en/cli/_meta.ts"]
    MDXFile["MDX content file<br/>content/en/cli/commands.md"]
    
    LanguageLayout["LanguageLayout<br/>Wraps with theme"]
    PageComponent["Page component<br/>Renders MDX"]
    
    Request --> NextRouter
    NextRouter --> LangParam
    NextRouter --> PathParam
    
    LangParam --> GetPageMap
    LangParam --> ImportPage
    PathParam --> ImportPage
    
    GetPageMap --> MetaFiles
    ImportPage --> MDXFile
    
    MetaFiles --> LanguageLayout
    MDXFile --> PageComponent
    
    LanguageLayout --> PageComponent
    PageComponent --> HTML["Static HTML output"]
```

### Static Parameter Generation

The `generateStaticParams` function in [website/app/[lang]/[[...mdxPath]]/page.jsx:5-15]() generates all possible page routes at build time:

```javascript
export const generateStaticParams = async () => {
  const originalGenerateParams = generateStaticParamsFor("mdxPath");
  const params = await originalGenerateParams();
  // Filter out image file paths
  return params.filter((param) => {
    const path = Array.isArray(param.mdxPath)
      ? param.mdxPath.join("/")
      : param.mdxPath || "";
    return !path.match(/\.(png|jpg|jpeg|gif|svg|ico|webp)$/i);
  });
};
```

This function:
1. Calls Nextra's `generateStaticParamsFor()` to enumerate all content files
2. Filters out image files (which shouldn't be treated as pages)
3. Returns an array of `{ mdxPath: string[] }` objects representing all routes

For each route, Next.js generates:
- A static HTML page
- Associated JavaScript bundles
- Metadata for SEO via `generateMetadata()`

**Sources:** [website/app/[lang]/[[...mdxPath]]/page.jsx:5-22]()

---

## Component Hierarchy

### Layout Component Stack

```mermaid
graph TB
    RootLayout["RootLayout<br/>app/layout.tsx<br/>Global fonts & styles"]
    LanguageLayout["LanguageLayout<br/>app/[lang]/layout.tsx<br/>Language-specific wrapper"]
    NextraLayout["Layout (Nextra)<br/>nextra-theme-docs<br/>Documentation theme"]
    NextraNavbar["Navbar (Nextra)<br/>Top navigation bar"]
    NextraSidebar["Sidebar (Nextra)<br/>Auto-generated from pageMap"]
    CustomNavbar["CustomNavbar<br/>src/components/custom-navbar.tsx<br/>Logo + GitHub link"]
    LanguageDropdown["LanguageDropdown<br/>src/components/language-dropdown.tsx<br/>Language switcher"]
    
    PageJSX["Page component<br/>app/[lang]/[[...mdxPath]]/page.jsx"]
    WrapperComponent["Wrapper<br/>mdx-components.tsx<br/>TOC & metadata context"]
    MDXContent["MDXContent<br/>Rendered MDX"]
    
    RootLayout --> LanguageLayout
    LanguageLayout --> NextraLayout
    
    NextraLayout --> NextraNavbar
    NextraLayout --> NextraSidebar
    NextraLayout --> PageJSX
    
    NextraNavbar --> CustomNavbar
    CustomNavbar --> LanguageDropdown
    
    PageJSX --> WrapperComponent
    WrapperComponent --> MDXContent
    
    PageMap["pageMap<br/>from getPageMap()"]
    PageMap --> NextraSidebar
    PageMap --> NextraLayout
```

### LanguageLayout Component

The `LanguageLayout` component [website/app/[lang]/layout.tsx:17-87]() serves as the primary wrapper for all documentation pages:

```typescript
const LanguageLayout: FC<LayoutProps> = async ({ children, params }) => {
  const { lang } = await params;
  
  let sourcePageMap = await getPageMap(`/${lang}`);
  
  const navbar = (
    <Navbar logo={...} projectLink='https://github.com/QwenLM/qwen-code'>
      <LanguageDropdown currentLang={lang} />
    </Navbar>
  );
  
  return (
    <Layout
      navbar={navbar}
      footer={null}
      docsRepositoryBase='https://github.com/QwenLM/qwen-code/blob/main/docs'
      i18n={[
        { locale: "en", name: "English" },
        { locale: "zh", name: "中文" },
        // ... more locales
      ]}
      pageMap={sourcePageMap}
      nextThemes={{ defaultTheme: "light" }}
    >
      {children}
    </Layout>
  );
};
```

This component:
- Extracts the `lang` parameter from the URL
- Fetches the language-specific navigation structure via `getPageMap()`
- Configures the Nextra `Layout` with custom navbar and i18n settings
- Passes the `pageMap` to enable sidebar navigation
- Wraps all child pages with the documentation theme

**Sources:** [website/app/[lang]/layout.tsx:17-87]()

### Page Rendering Flow

The page rendering component [website/app/[lang]/[[...mdxPath]]/page.jsx:27-39]() handles MDX content loading:

```javascript
const Page = async (props) => {
  const params = await props.params;
  const result = await importPage(params.mdxPath, params.lang);
  const { default: MDXContent, toc, metadata, sourceCode } = result;
  
  return (
    <Wrapper toc={toc} metadata={metadata} sourceCode={sourceCode}>
      <MDXContent {...props} params={params} />
    </Wrapper>
  );
};
```

The `importPage()` function returns:
- `MDXContent` - The compiled MDX component
- `toc` - Table of contents extracted from headings
- `metadata` - Frontmatter and page metadata
- `sourceCode` - Raw source for display (if needed)

The `Wrapper` component (defined in `mdx-components.tsx`) provides context for the TOC and metadata to other components.

**Sources:** [website/app/[lang]/[[...mdxPath]]/page.jsx:27-39](), [website/mdx-components.tsx]()

---

## Static Site Generation

### Build Process

The build process transforms the source code into a fully static website:

```mermaid
graph LR
    Source["Source Files<br/>app/, content/"]
    
    NextBuild["next build<br/>Static generation"]
    GenParams["generateStaticParams<br/>Enumerate all routes"]
    RenderPages["Render each page<br/>HTML + CSS + JS"]
    
    OutDir["out/ directory<br/>Static HTML files"]
    Pagefind["pagefind CLI<br/>Generate search index"]
    PagefindIndex["out/_pagefind/<br/>Search index"]
    
    Source --> NextBuild
    NextBuild --> GenParams
    GenParams --> RenderPages
    RenderPages --> OutDir
    
    OutDir --> Pagefind
    Pagefind --> PagefindIndex
    
    Deploy["GitHub Pages<br/>Static hosting"]
    
    PagefindIndex --> Deploy
    OutDir --> Deploy
```

The build configuration in [website/next.config.mjs:15-31]() sets critical options:

```javascript
export default withNextra({
  reactStrictMode: true,
  basePath: assetPrefix,        // "/qwen-code-docs" in production
  assetPrefix: assetPrefix,      // CDN/path prefix for assets
  i18n: {
    locales: ["en", "zh", "de", "fr", "ru", "ja"],
    defaultLocale: "en",
  },
  output: "export",              // Generate static files
  trailingSlash: true,           // Add trailing slashes to URLs
  images: {
    unoptimized: true,           // Required for static export
  },
});
```

Key settings:
- **`output: "export"`** - Enables static export mode (no server required)
- **`basePath` and `assetPrefix`** - Set to `/qwen-code-docs` in production for GitHub Pages subdirectory hosting
- **`trailingSlash: true`** - Ensures clean URLs with trailing slashes
- **`images.unoptimized: true`** - Disables Next.js image optimization (required for static export)

**Sources:** [website/next.config.mjs:12-31](), [website/package.json:6-8]()

### Post-Build Search Indexing

After the Next.js build completes, the `postbuild` script runs Pagefind [website/package.json:8]():

```json
"postbuild": "pagefind --site out --output-path out/_pagefind"
```

Pagefind crawls the generated HTML files in the `out/` directory and creates a client-side search index in `out/_pagefind/`. This allows fast, privacy-respecting search without server-side indexing.

**Sources:** [website/package.json:8]()

---

## Deployment Architecture

### CI/CD Pipeline

The deployment workflow [.github/workflows/deploy-docs.yml:1-38]() automates the build and deployment process:

```mermaid
graph TB
    Push["Push to main branch"]
    
    Checkout["Checkout code<br/>actions/checkout@v4"]
    SetupNode["Setup Node.js 18<br/>actions/setup-node@v3"]
    Install["npm install<br/>Install dependencies"]
    Build["npm run build<br/>Static generation + Pagefind"]
    Deploy["Deploy to GitHub Pages<br/>peaceiris/actions-gh-pages@v3"]
    
    GHPages["GitHub Pages<br/>https://qwenlm.github.io/<br/>qwen-code-docs/"]
    
    Push --> Checkout
    Checkout --> SetupNode
    SetupNode --> Install
    Install --> Build
    Build --> Deploy
    Deploy --> GHPages
```

The workflow runs on every push to the `main` branch:

1. **Checkout** - Clones the repository
2. **Setup Node.js 18** - Installs Node.js runtime
3. **Install dependencies** - Runs `npm install` in the `website/` directory
4. **Build** - Executes `npm run build`, which:
   - Runs `next build` to generate static files
   - Runs `pagefind` to create the search index
5. **Deploy** - Uses `peaceiris/actions-gh-pages@v3` to push the `out/` directory to the `gh-pages` branch

The site is then accessible at `https://qwenlm.github.io/qwen-code-docs/`.

**Sources:** [.github/workflows/deploy-docs.yml:1-38]()

### Production URL Structure

In production, the site is deployed to a subdirectory of GitHub Pages. The URL structure is:

```
https://qwenlm.github.io/qwen-code-docs/           # Root (redirects to /en/)
https://qwenlm.github.io/qwen-code-docs/en/        # English homepage
https://qwenlm.github.io/qwen-code-docs/en/cli/    # CLI docs section
https://qwenlm.github.io/qwen-code-docs/zh/        # Chinese homepage
```

The `assetPrefix` and `basePath` settings [website/next.config.mjs:12-18]() ensure all asset paths and internal links are prefixed with `/qwen-code-docs` in production. This is determined by the `NODE_ENV` environment variable:

```javascript
const isProduction = process.env.NODE_ENV === "production";
const assetPrefix = isProduction ? "/qwen-code-docs" : "";
```

**Sources:** [website/next.config.mjs:12-18]()

---

## Landing Page Architecture

The landing page uses a different rendering strategy than documentation pages. While documentation pages are rendered through Nextra's MDX system, the landing page is a React component that bypasses the documentation theme:

```mermaid
graph TB
    RootPage["app/page.tsx<br/>Root page handler"]
    IndexPage["src/page/index.tsx<br/>Landing page component"]
    
    CustomNavbar["CustomNavbar<br/>Logo + links"]
    HeroSection["HeroSection<br/>Value proposition"]
    FeaturesSection["FeaturesSection<br/>Feature cards"]
    ComparisonSection["ComparisonSection<br/>vs competitors"]
    UsageExamples["UsageExamples<br/>Code examples"]
    ProductHighlights["ProductHighlights<br/>Key features"]
    
    GlobalStyles["globals.css<br/>Tailwind + custom styles"]
    
    RootPage --> IndexPage
    IndexPage --> CustomNavbar
    IndexPage --> HeroSection
    IndexPage --> FeaturesSection
    IndexPage --> ComparisonSection
    IndexPage --> UsageExamples
    IndexPage --> ProductHighlights
    
    GlobalStyles --> IndexPage
```

The landing page [website/src/page/index.tsx:11-47]() composes marketing-focused components without the documentation theme's sidebar or TOC. This provides a clean, marketing-oriented first impression separate from the technical documentation structure.

**Sources:** [website/src/page/index.tsx:1-50]()

---

## Summary

The Qwen Code documentation website architecture is built on these core principles:

1. **Static-First**: Everything is pre-rendered at build time using Next.js's static export mode
2. **Nextra-Powered**: Leverages Nextra for MDX processing, navigation, and documentation theming
3. **Multi-Language**: Six languages supported through Next.js i18n and dynamic `[lang]` routing
4. **File-Based**: Content organization mirrors URL structure through MDX files and `_meta.ts` navigation files
5. **Component-Based**: React components provide modular, reusable UI elements
6. **CI/CD Automated**: GitHub Actions handles build and deployment on every commit

The architecture separates concerns cleanly: Next.js handles routing and static generation, Nextra provides documentation-specific features, and custom components handle branding and specialized UI needs. This separation allows the documentation content to be managed independently while maintaining a consistent, professional presentation.

---

# Page: Styling and Theming System

# Styling and Theming System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/app/layout.tsx](website/app/layout.tsx)
- [website/src/components/font-loader.tsx](website/src/components/font-loader.tsx)
- [website/src/styles/globals.css](website/src/styles/globals.css)

</details>



## Purpose and Scope

This document describes the comprehensive styling and theming architecture of the Qwen Code documentation website. The system combines Tailwind CSS v4.1.10, Nextra's documentation theme, and custom CSS to create a modern, terminal-inspired aesthetic with Claude Code-inspired purple/orange gradients. It implements a perceptually uniform color system using the oklch color space with full light/dark mode support.

The styling system includes:
- Global CSS framework integration (Tailwind, Nextra theme)
- CSS custom properties with semantic naming
- Dynamic font loading with environment-aware asset paths
- Custom visual elements (terminal effects, gradient text, animated cursors)
- Responsive utilities and comparison table styling

For details on specific subsystems:
- CSS variables and color system: see [Global Styles and CSS Variables](#3.1)
- Font loading implementation: see [Font Loading System](#3.2)
- Terminal effects and UI components: see [Custom UI Styles](#3.3)

---

## Styling Architecture Overview

The styling system is built in three primary layers that cascade from framework foundations to custom application styles:

| Layer | Technologies | Purpose | Key Files |
|-------|-------------|---------|-----------|
| **Framework Layer** | Tailwind CSS, tw-animate-css, Nextra theme | Utility-first CSS framework and documentation base styles | `globals.css:1-3`() |
| **Variable Layer** | CSS Custom Properties (oklch) | Semantic color tokens for theming | `globals.css:192-259`() |
| **Custom Layer** | Application-specific CSS | Terminal aesthetics, gradients, animations | `globals.css:11-150`() |
| **Font System** | Static Google Fonts + Dynamic local fonts | Typography across monospace, display, and UI typefaces | `globals.css:6-7`(), `font-loader.tsx`() |

### Styling System Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        RootLayout["RootLayout Component<br/>(layout.tsx)"]
        GlobalCSS["globals.css<br/>Main Stylesheet"]
    end
    
    subgraph "Framework Layer"
        Tailwind["Tailwind CSS v4.1.10<br/>@import tailwindcss"]
        TWAnimate["tw-animate-css<br/>@import tw-animate-css"]
        NextraTheme["nextra-theme-docs/style.css<br/>Documentation theme"]
    end
    
    subgraph "Variable System"
        RootVars[":root Selector<br/>Light mode variables<br/>globals.css:192-225"]
        DarkVars[".dark Selector<br/>Dark mode variables<br/>globals.css:227-259"]
        SemanticVars["Semantic Tokens<br/>--background, --foreground<br/>--primary, --secondary<br/>--muted, --accent, etc."]
        OKLCH["OKLCH Color Space<br/>oklch(L C H / A)<br/>Perceptually uniform"]
    end
    
    subgraph "Font System"
        GoogleFonts["Static Google Fonts<br/>JetBrains Mono<br/>Fira Code<br/>globals.css:7"]
        FontLoader["FontLoader Component<br/>font-loader.tsx<br/>Client-side injection"]
        MonotonFont["Monoton Font<br/>/fonts/Monoton/*.ttf"]
        OrbitronFont["Orbitron Font<br/>/fonts/Orbitron/*.ttf<br/>Variable + 6 static weights"]
    end
    
    subgraph "Custom Styles"
        TerminalCSS["Terminal Aesthetic<br/>cursor-blink animation<br/>terminal-glow effect<br/>scanlines overlay"]
        GradientCSS["Gradient Utilities<br/>gradient-text (purple)<br/>gradient-text-accent (orange)<br/>Claude-inspired"]
        ComponentCSS["Component Styles<br/>btn-primary-gradient<br/>comparison-table<br/>feature-badge-*"]
        AnimationCSS["Animations<br/>@keyframes cursor-blink<br/>hover transitions<br/>transform effects"]
    end
    
    subgraph "Application Layer"
        Head["Nextra Head<br/>Theme color config<br/>layout.tsx:38-46"]
        Body["Body Element<br/>layout.tsx:48-51"]
        Children["Page Content<br/>children prop"]
    end
    
    subgraph "Browser Rendering"
        Hydration["Client Hydration<br/>suppressHydrationWarning"]
        DynamicFonts["Dynamic Font Injection<br/>FontLoader useEffect<br/>document.head.appendChild"]
        VisualRender["Visual Rendering<br/>CSS cascade applied<br/>Theme variables resolved"]
    end
    
    RootLayout --> Head
    RootLayout --> Body
    Body --> FontLoader
    Body --> Children
    
    GlobalCSS --> Tailwind
    GlobalCSS --> TWAnimate
    GlobalCSS --> NextraTheme
    
    GlobalCSS --> RootVars
    GlobalCSS --> DarkVars
    RootVars --> SemanticVars
    DarkVars --> SemanticVars
    SemanticVars --> OKLCH
    
    GlobalCSS --> GoogleFonts
    FontLoader --> MonotonFont
    FontLoader --> OrbitronFont
    
    GlobalCSS --> TerminalCSS
    GlobalCSS --> GradientCSS
    GlobalCSS --> ComponentCSS
    GlobalCSS --> AnimationCSS
    
    Tailwind --> Hydration
    NextraTheme --> Hydration
    SemanticVars --> Hydration
    GoogleFonts --> Hydration
    
    FontLoader --> DynamicFonts
    DynamicFonts --> VisualRender
    Hydration --> VisualRender
    
    OKLCH --> VisualRender
    TerminalCSS --> VisualRender
    GradientCSS --> VisualRender
    ComponentCSS --> VisualRender
```

**Sources:** [website/src/styles/globals.css:1-260](), [website/app/layout.tsx:1-56](), [website/src/components/font-loader.tsx:1-95]()

---

## Style Application Flow

The styling system applies styles through both server-side rendering and client-side hydration. The `RootLayout` component serves as the entry point, loading global styles at build time while the `FontLoader` component dynamically injects font definitions during hydration.

### Style Loading Pipeline

```mermaid
graph LR
    subgraph "Build Time"
        TSX["RootLayout TSX<br/>layout.tsx:35-54"]
        ImportStyles["Import Nextra Theme<br/>layout.tsx:6"]
        ProcessCSS["Process globals.css<br/>Tailwind compilation"]
        StaticFonts["Load Google Fonts<br/>JetBrains Mono, Fira Code"]
    end
    
    subgraph "Server Render"
        HTMLElement["HTML Element<br/>suppressHydrationWarning<br/>layout.tsx:37"]
        HeadComponent["Nextra Head Component<br/>Theme color config<br/>layout.tsx:38-46"]
        BodyElement["Body Element<br/>layout.tsx:48"]
        FontLoaderSSR["FontLoader Component<br/>Returns null on server<br/>font-loader.tsx:94"]
        ChildrenSSR["Page Content SSR"]
    end
    
    subgraph "Client Hydration"
        HydrationStart["React Hydration<br/>suppressHydrationWarning"]
        FontLoaderClient["FontLoader useEffect<br/>font-loader.tsx:5-92"]
        EnvDetection["Environment Detection<br/>NODE_ENV check<br/>font-loader.tsx:7-8"]
        PathPrefix["Font Path Prefix<br/>/qwen-code-docs or empty<br/>font-loader.tsx:8"]
        CreateStyle["Create Style Element<br/>document.createElement<br/>font-loader.tsx:80-82"]
        InjectFonts["Inject @font-face Rules<br/>Monoton + Orbitron<br/>font-loader.tsx:11-76"]
        AppendHead["Append to Document Head<br/>document.head.appendChild<br/>font-loader.tsx:83"]
    end
    
    subgraph "Runtime"
        CSSApplied["CSS Cascade Applied<br/>Framework + Custom styles"]
        VarsResolved["Theme Variables Resolved<br/>:root or .dark"]
        FontsAvailable["Fonts Available<br/>font-family declarations work"]
        PageRendered["Page Fully Rendered<br/>All styles active"]
    end
    
    TSX --> ImportStyles
    TSX --> ProcessCSS
    ProcessCSS --> StaticFonts
    
    ImportStyles --> HeadComponent
    ProcessCSS --> HeadComponent
    StaticFonts --> HeadComponent
    
    HTMLElement --> HeadComponent
    HTMLElement --> BodyElement
    BodyElement --> FontLoaderSSR
    BodyElement --> ChildrenSSR
    
    ChildrenSSR --> HydrationStart
    HydrationStart --> FontLoaderClient
    FontLoaderClient --> EnvDetection
    EnvDetection --> PathPrefix
    PathPrefix --> CreateStyle
    CreateStyle --> InjectFonts
    InjectFonts --> AppendHead
    
    HeadComponent --> CSSApplied
    AppendHead --> FontsAvailable
    CSSApplied --> VarsResolved
    VarsResolved --> FontsAvailable
    FontsAvailable --> PageRendered
```

**Sources:** [website/app/layout.tsx:35-56](), [website/src/components/font-loader.tsx:4-92]()

---

## Theme System and CSS Variables

The styling system uses CSS custom properties defined in the `oklch` color space for perceptually uniform color gradients. The oklch format provides three parameters: Lightness (0-1), Chroma (saturation, 0-0.4), and Hue (0-360 degrees).

### Color Variable Structure

| Variable Category | Light Mode Example | Dark Mode Example | Usage |
|-------------------|-------------------|-------------------|-------|
| **Background** | `oklch(1 0 0)` (white) | `oklch(0.145 0 0)` (near black) | Page backgrounds |
| **Foreground** | `oklch(0.145 0 0)` (dark) | `oklch(0.985 0 0)` (light) | Text color |
| **Primary** | `oklch(0.205 0 0)` | `oklch(0.922 0 0)` | Primary actions |
| **Muted** | `oklch(0.97 0 0)` | `oklch(0.269 0 0)` | Secondary UI |
| **Border** | `oklch(0.922 0 0)` | `oklch(1 0 0 / 10%)` (with alpha) | Borders, dividers |
| **Chart Colors** | 5 distinct hues | 5 distinct hues | Data visualization |

### Theme Variable System

```mermaid
graph TB
    subgraph "CSS Selectors"
        RootSelector[":root Selector<br/>globals.css:192"]
        DarkSelector[".dark Selector<br/>globals.css:227"]
    end
    
    subgraph "Core Color Variables"
        Background["--background<br/>Light: oklch(1 0 0)<br/>Dark: oklch(0.145 0 0)"]
        Foreground["--foreground<br/>Light: oklch(0.145 0 0)<br/>Dark: oklch(0.985 0 0)"]
        Card["--card, --card-foreground<br/>Card backgrounds and text"]
        Popover["--popover, --popover-foreground<br/>Popup/tooltip colors"]
    end
    
    subgraph "Semantic Variables"
        Primary["--primary, --primary-foreground<br/>Primary actions"]
        Secondary["--secondary, --secondary-foreground<br/>Secondary actions"]
        Muted["--muted, --muted-foreground<br/>Subdued UI elements"]
        Accent["--accent, --accent-foreground<br/>Accent highlights"]
        Destructive["--destructive<br/>Error/warning states"]
    end
    
    subgraph "UI Element Variables"
        Border["--border<br/>Border colors"]
        Input["--input<br/>Input field borders"]
        Ring["--ring<br/>Focus ring colors"]
        Radius["--radius: 0.625rem<br/>Border radius constant"]
    end
    
    subgraph "Specialized Variables"
        ChartVars["--chart-1 through --chart-5<br/>5 distinct chart colors<br/>globals.css:212-216, 246-250"]
        SidebarVars["--sidebar, --sidebar-*<br/>Nextra sidebar theming<br/>globals.css:217-224, 251-258"]
    end
    
    subgraph "Application in Code"
        HSLFunction["hsl(var(--background))<br/>Used in custom classes<br/>globals.css:69-74"]
        TailwindClasses["Tailwind utilities<br/>bg-background, text-foreground<br/>border-border, etc."]
        CustomClasses["Custom CSS classes<br/>comparison-table-header<br/>gradient backgrounds"]
    end
    
    RootSelector --> Background
    RootSelector --> Foreground
    RootSelector --> Card
    RootSelector --> Popover
    RootSelector --> Primary
    RootSelector --> Secondary
    RootSelector --> Muted
    RootSelector --> Accent
    RootSelector --> Destructive
    RootSelector --> Border
    RootSelector --> Input
    RootSelector --> Ring
    RootSelector --> Radius
    RootSelector --> ChartVars
    RootSelector --> SidebarVars
    
    DarkSelector --> Background
    DarkSelector --> Foreground
    DarkSelector --> Card
    DarkSelector --> Popover
    DarkSelector --> Primary
    DarkSelector --> Secondary
    DarkSelector --> Muted
    DarkSelector --> Accent
    DarkSelector --> Destructive
    DarkSelector --> Border
    DarkSelector --> Input
    DarkSelector --> Ring
    DarkSelector --> ChartVars
    DarkSelector --> SidebarVars
    
    Background --> HSLFunction
    Foreground --> HSLFunction
    Card --> HSLFunction
    Muted --> HSLFunction
    Border --> HSLFunction
    
    Primary --> TailwindClasses
    Secondary --> TailwindClasses
    Accent --> TailwindClasses
    
    HSLFunction --> CustomClasses
```

**Sources:** [website/src/styles/globals.css:192-259]()

The system defines 32 semantic color variables for light mode and 30 for dark mode. The `.dark` selector automatically switches themes based on the user's preference or manual toggle, with all variables redefined for dark mode contexts.

---

## Font Management

The font system employs a hybrid approach combining static Google Fonts imports and dynamic client-side font injection for local assets.

### Font Loading Strategy

| Font | Loading Method | Weights | Usage | File Location |
|------|---------------|---------|-------|---------------|
| **JetBrains Mono** | Static Google Fonts | 100-800 (variable + italic) | Code blocks, terminal text | `globals.css:7`() |
| **Fira Code** | Static Google Fonts | 300-700 | Alternative code font | `globals.css:7`() |
| **Monoton** | Dynamic injection | Regular (400) | Display typography | `/fonts/Monoton/Monoton-Regular.ttf` |
| **Orbitron** | Dynamic injection | 400-900 (variable + 6 static) | UI typography | `/fonts/Orbitron/*.ttf` |

### Font Injection Process

```mermaid
graph LR
    subgraph "FontLoader Component"
        UseEffect["useEffect Hook<br/>font-loader.tsx:5"]
        EnvCheck["Environment Check<br/>process.env.NODE_ENV<br/>font-loader.tsx:7"]
        ProdPath["Production Path<br/>/qwen-code-docs<br/>font-loader.tsx:8"]
        DevPath["Development Path<br/>empty string<br/>font-loader.tsx:8"]
    end
    
    subgraph "Font Definitions"
        MonotonFace["Monoton @font-face<br/>font-loader.tsx:13-19<br/>url: fontPrefix/fonts/Monoton/..."]
        OrbitronVariable["Orbitron Variable<br/>font-loader.tsx:22-28<br/>font-weight: 400 900<br/>truetype-variations"]
        OrbitronStatic1["Orbitron Regular<br/>font-loader.tsx:30-36<br/>font-weight: 400"]
        OrbitronStatic2["Orbitron Medium<br/>font-loader.tsx:38-44<br/>font-weight: 500"]
        OrbitronStatic3["Orbitron SemiBold<br/>font-loader.tsx:46-52<br/>font-weight: 600"]
        OrbitronStatic4["Orbitron Bold<br/>font-loader.tsx:54-60<br/>font-weight: 700"]
        OrbitronStatic5["Orbitron ExtraBold<br/>font-loader.tsx:62-68<br/>font-weight: 800"]
        OrbitronStatic6["Orbitron Black<br/>font-loader.tsx:70-76<br/>font-weight: 900"]
    end
    
    subgraph "DOM Injection"
        CreateElement["document.createElement('style')<br/>font-loader.tsx:80"]
        SetContent["style.textContent = fontStyles<br/>font-loader.tsx:81"]
        SetID["style.id = 'dynamic-fonts'<br/>font-loader.tsx:82"]
        AppendToHead["document.head.appendChild(style)<br/>font-loader.tsx:83"]
    end
    
    subgraph "CSS Usage"
        MonotonClass[".monoton-font<br/>globals.css:35-38<br/>font-family: Monoton"]
        OrbitronClass[".orbitron-font<br/>globals.css:40-43<br/>font-family: Orbitron"]
        TerminalClass[".terminal-text<br/>globals.css:27-29<br/>JetBrains Mono, Fira Code"]
        CodeClass[".code-font<br/>globals.css:31-33<br/>JetBrains Mono, Fira Code"]
    end
    
    UseEffect --> EnvCheck
    EnvCheck -->|production| ProdPath
    EnvCheck -->|development| DevPath
    
    ProdPath --> MonotonFace
    DevPath --> MonotonFace
    ProdPath --> OrbitronVariable
    DevPath --> OrbitronVariable
    
    OrbitronVariable --> OrbitronStatic1
    OrbitronStatic1 --> OrbitronStatic2
    OrbitronStatic2 --> OrbitronStatic3
    OrbitronStatic3 --> OrbitronStatic4
    OrbitronStatic4 --> OrbitronStatic5
    OrbitronStatic5 --> OrbitronStatic6
    
    MonotonFace --> CreateElement
    OrbitronStatic6 --> CreateElement
    CreateElement --> SetContent
    SetContent --> SetID
    SetID --> AppendToHead
    
    AppendToHead --> MonotonClass
    AppendToHead --> OrbitronClass
    MonotonClass --> UsageInComponents["Component Usage"]
    OrbitronClass --> UsageInComponents
    TerminalClass --> UsageInComponents
    CodeClass --> UsageInComponents
```

**Sources:** [website/src/components/font-loader.tsx:4-92](), [website/src/styles/globals.css:6-43]()

The `FontLoader` component uses environment detection to set the correct asset path prefix. In production (GitHub Pages), it prepends `/qwen-code-docs` to all font URLs. The component injects all font-face definitions in a single style element with the id `dynamic-fonts`, which is cleaned up on component unmount via the `useEffect` return function [font-loader.tsx:86-91]().

---

## Custom Style Classes

The styling system defines numerous custom CSS classes for specific visual effects and component styling:

### Terminal Aesthetic Classes

| Class | Purpose | Implementation | File Reference |
|-------|---------|----------------|----------------|
| `.terminal-cursor` | Blinking cursor animation | `animation: cursor-blink 1s infinite` | `globals.css:23-25`() |
| `@keyframes cursor-blink` | Cursor opacity animation | 0-50%: opacity 1, 51-100%: opacity 0 | `globals.css:12-21`() |
| `.terminal-text` | Monospace terminal font | `font-family: JetBrains Mono, Fira Code, ...` | `globals.css:27-29`() |
| `.terminal-glow` | Purple glow text shadow | `text-shadow: 0 0 5px/10px/15px #8b5cf6` | `globals.css:61-63`() |
| `.scanlines::before` | CRT scanline effect | Gradient overlay with 2px repeating pattern | `globals.css:139-150`() |

### Gradient Text Classes

The gradient system uses linear gradients with purple and orange color schemes inspired by Claude Code:

```css
/* Purple gradient (primary) */
.gradient-text {
  background: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 50%, #6d28d9 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

/* Orange gradient (accent) */
.gradient-text-accent {
  background: linear-gradient(135deg, #f59e0b 0%, #f97316 50%, #ea580c 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}
```

**Sources:** [website/src/styles/globals.css:46-58]()

### Button Styles

The `.btn-primary-gradient` class provides interactive button styling with hover effects:

- Base: Purple gradient background [globals.css:78-82]()
- Hover: Darker gradient + vertical translation + box shadow [globals.css:84-88]()
- Transition: All properties with 0.3s ease timing

### Comparison Table Styles

A comprehensive set of classes for the feature comparison tables on the landing page:

| Class | Purpose | Key Styles |
|-------|---------|------------|
| `.comparison-table` | Table container | Border radius 1rem, box shadow |
| `.comparison-table-header` | Header row | Gradient background, border bottom |
| `.comparison-table-row` | Body rows | Hover state with muted background |
| `.comparison-category-header` | Section headers | Gradient background, font weight 600 |
| `.feature-badge-qwen` | Qwen feature indicator | Purple gradient, white text |
| `.feature-badge-claude` | Claude feature indicator | Orange gradient, white text |

**Sources:** [website/src/styles/globals.css:90-136]()

### Hero Background

The `.hero-gradient` class creates a subtle purple-tinted background gradient using HSL theme variables:

```css
.hero-gradient {
  background: linear-gradient(
    135deg,
    hsl(var(--background)) 0%,
    hsl(var(--background) / 0.98) 25%,
    hsl(262 75% 50% / 0.03) 50%,  /* Purple tint */
    hsl(var(--background) / 0.98) 75%,
    hsl(var(--background)) 100%
  );
}
```

**Sources:** [website/src/styles/globals.css:66-75]()

---

## Integration with RootLayout

The styling system is initialized in the `RootLayout` component, which serves as the root of the React component tree:

1. **HTML Element**: Uses `suppressHydrationWarning` attribute to prevent hydration mismatches between server and client [layout.tsx:37]()
2. **Nextra Head Component**: Configures theme color with hue 248 and saturation 74 for both light and dark modes [layout.tsx:38-46]()
3. **FontLoader Component**: Rendered in the body before children to inject fonts during hydration [layout.tsx:49]()
4. **Global Styles**: Imported via `import "nextra-theme-docs/style.css"` at the top of the file [layout.tsx:6]()

The `globals.css` file is processed through Tailwind's `@source` directive [globals.css:4]() which scans all `.ts` and `.tsx` files for utility class usage, enabling tree-shaking of unused CSS.

**Sources:** [website/app/layout.tsx:35-56]()

---

# Page: Global Styles and CSS Variables

# Global Styles and CSS Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/app/layout.tsx](website/app/layout.tsx)
- [website/src/components/font-loader.tsx](website/src/components/font-loader.tsx)
- [website/src/styles/globals.css](website/src/styles/globals.css)

</details>



This document details the global stylesheet structure and CSS variable system used throughout the Qwen Code documentation website. It covers the CSS import hierarchy, the oklch-based color system, light/dark mode theming, CSS custom properties, and Tailwind CSS integration.

For information about dynamic font loading (Monoton, Orbitron), see [Font Loading System](#3.2). For custom CSS classes and UI patterns (terminal aesthetic, gradient text, buttons), see [Custom UI Styles](#3.3).

## Overview

The global styling system is defined in [website/src/styles/globals.css:1-260]() and serves as the central styling entry point for the entire application. It combines:

- **Framework imports**: Tailwind CSS v4, tw-animate-css, and Nextra theme base
- **External fonts**: Google Fonts for monospace typefaces (JetBrains Mono, Fira Code)
- **CSS variable system**: oklch-based color definitions for light and dark modes
- **Custom utilities**: Animation keyframes, font family classes, and responsive helpers

The stylesheet is imported in [website/app/layout.tsx:6]() via the Nextra theme import, making it available globally across all pages.

**Sources**: [website/src/styles/globals.css:1-260](), [website/app/layout.tsx:1-57]()

## CSS Import Hierarchy

The stylesheet follows a layered import structure that determines style precedence and loading order:

```mermaid
graph TD
    GlobCSS["globals.css<br/>Main Stylesheet"]
    
    subgraph "Framework Layer"
        TW["@import tailwindcss<br/>Line 1"]
        TWAnim["@import tw-animate-css<br/>Line 2"]
        NextraTheme["@import nextra-theme-docs/style.css<br/>Line 3"]
    end
    
    subgraph "Source Files"
        TSXFiles["@source ../**/*.{ts,tsx}<br/>Line 4"]
    end
    
    subgraph "External Fonts"
        GoogleFonts["@import Google Fonts<br/>JetBrains Mono, Fira Code<br/>Line 7"]
    end
    
    subgraph "Custom Definitions"
        Keyframes["@keyframes cursor-blink<br/>Lines 12-21"]
        FontClasses["Font utility classes<br/>Lines 23-43"]
        GradientClasses["Gradient utilities<br/>Lines 46-58"]
        AnimClasses["Animation utilities<br/>Lines 60-150"]
        ResponsiveClasses["Responsive utilities<br/>Lines 152-180"]
        CSSVars["CSS Variables<br/>Lines 192-259"]
    end
    
    GlobCSS --> TW
    GlobCSS --> TWAnim
    GlobCSS --> NextraTheme
    GlobCSS --> TSXFiles
    GlobCSS --> GoogleFonts
    GlobCSS --> Keyframes
    GlobCSS --> FontClasses
    GlobCSS --> GradientClasses
    GlobCSS --> AnimClasses
    GlobCSS --> ResponsiveClasses
    GlobCSS --> CSSVars
    
    TW -.->|"Base styles"| Cascade["CSS Cascade"]
    TWAnim -.->|"Animation utilities"| Cascade
    NextraTheme -.->|"Documentation theme"| Cascade
    GoogleFonts -.->|"Font definitions"| Cascade
    CSSVars -.->|"Theme variables"| Cascade
```

**Sources**: [website/src/styles/globals.css:1-10]()

### Import Order

| Order | Import | Purpose |
|-------|--------|---------|
| 1 | `tailwindcss` | Core Tailwind CSS framework providing utility classes |
| 2 | `tw-animate-css` | Extended animation utilities for Tailwind |
| 3 | `nextra-theme-docs/style.css` | Base documentation theme styles from Nextra |
| 4 | `@source "../**/*.{ts,tsx}"` | Tailwind source configuration for component scanning |
| 5 | Google Fonts URL | External font imports for monospace typefaces |

**Sources**: [website/src/styles/globals.css:1-7]()

## CSS Variable System Architecture

The styling system uses CSS custom properties (variables) defined with the modern `oklch` color space, providing perceptually uniform colors across light and dark modes.

```mermaid
graph TB
    subgraph "Root Scope :root"
        LightVars["Light Mode Variables<br/>Lines 192-225"]
        RadiusVar["--radius: 0.625rem"]
    end
    
    subgraph "Dark Scope .dark"
        DarkVars["Dark Mode Variables<br/>Lines 227-259"]
    end
    
    subgraph "Semantic Color Categories"
        Background["Background Colors<br/>--background, --foreground"]
        Card["Card Colors<br/>--card, --card-foreground"]
        Popover["Popover Colors<br/>--popover, --popover-foreground"]
        Primary["Primary Colors<br/>--primary, --primary-foreground"]
        Secondary["Secondary Colors<br/>--secondary, --secondary-foreground"]
        Muted["Muted Colors<br/>--muted, --muted-foreground"]
        Accent["Accent Colors<br/>--accent, --accent-foreground"]
        Destructive["Destructive Colors<br/>--destructive"]
        Borders["Border & Input<br/>--border, --input, --ring"]
        Charts["Chart Colors<br/>--chart-1 through --chart-5"]
        Sidebar["Sidebar Colors<br/>--sidebar-*"]
    end
    
    subgraph "Color Format"
        OKLCH["oklch() Function<br/>L C H / Alpha"]
    end
    
    LightVars --> Background
    LightVars --> Card
    LightVars --> Popover
    LightVars --> Primary
    LightVars --> Secondary
    LightVars --> Muted
    LightVars --> Accent
    LightVars --> Destructive
    LightVars --> Borders
    LightVars --> Charts
    LightVars --> Sidebar
    LightVars --> RadiusVar
    
    DarkVars --> Background
    DarkVars --> Card
    DarkVars --> Popover
    DarkVars --> Primary
    DarkVars --> Secondary
    DarkVars --> Muted
    DarkVars --> Accent
    DarkVars --> Destructive
    DarkVars --> Borders
    DarkVars --> Charts
    DarkVars --> Sidebar
    
    Background --> OKLCH
    Card --> OKLCH
    Popover --> OKLCH
    Primary --> OKLCH
    Secondary --> OKLCH
    Muted --> OKLCH
    Accent --> OKLCH
    Destructive --> OKLCH
    Borders --> OKLCH
    Charts --> OKLCH
    Sidebar --> OKLCH
```

**Sources**: [website/src/styles/globals.css:192-259]()

### CSS Variable Naming Convention

All CSS variables follow a semantic naming pattern that describes their purpose rather than their visual appearance:

| Variable Category | Pattern | Example |
|------------------|---------|---------|
| Background | `--background`, `--foreground` | Base page colors |
| Components | `--{component}`, `--{component}-foreground` | `--card`, `--popover` |
| States | `--{state}`, `--{state}-foreground` | `--primary`, `--secondary`, `--muted` |
| Borders | `--border`, `--input`, `--ring` | Border and input styling |
| Charts | `--chart-{n}` | `--chart-1` through `--chart-5` |
| Sidebar | `--sidebar-{property}` | Navigation-specific colors |
| Radius | `--radius` | Border radius value |

**Sources**: [website/src/styles/globals.css:192-259]()

## OKLCH Color Space

The color system exclusively uses the `oklch()` color function, which provides:

- **Perceptual uniformity**: Equal numeric changes produce equal perceived changes
- **Wide gamut support**: Access to more vibrant colors than sRGB
- **Predictable lightness**: The L value directly corresponds to perceived brightness

### OKLCH Syntax

```
oklch(L C H / Alpha)
```

Where:
- **L** (Lightness): 0 (black) to 1 (white)
- **C** (Chroma): 0 (gray) to ~0.4 (vivid)
- **H** (Hue): 0-360 degrees
- **Alpha**: Optional opacity (0-1 or percentage)

**Sources**: [website/src/styles/globals.css:192-259]()

## Light Mode Variables

The `:root` selector defines default (light mode) color values:

```mermaid
graph LR
    subgraph "Core Colors"
        BG_L["--background<br/>oklch(1 0 0)<br/>Pure white"]
        FG_L["--foreground<br/>oklch(0.145 0 0)<br/>Near black"]
    end
    
    subgraph "Component Colors"
        CARD_L["--card<br/>oklch(1 0 0)<br/>White"]
        POP_L["--popover<br/>oklch(1 0 0)<br/>White"]
    end
    
    subgraph "State Colors"
        PRIM_L["--primary<br/>oklch(0.205 0 0)<br/>Dark gray"]
        SEC_L["--secondary<br/>oklch(0.97 0 0)<br/>Light gray"]
        MUTE_L["--muted<br/>oklch(0.97 0 0)<br/>Light gray"]
        ACC_L["--accent<br/>oklch(0.97 0 0)<br/>Light gray"]
    end
    
    subgraph "Functional Colors"
        DESTR_L["--destructive<br/>oklch(0.577 0.245 27.325)<br/>Red-orange"]
        BORDER_L["--border<br/>oklch(0.922 0 0)<br/>Light gray"]
    end
    
    subgraph "Chart Colors"
        CH1_L["--chart-1<br/>oklch(0.646 0.222 41.116)"]
        CH2_L["--chart-2<br/>oklch(0.6 0.118 184.704)"]
        CH3_L["--chart-3<br/>oklch(0.398 0.07 227.392)"]
        CH4_L["--chart-4<br/>oklch(0.828 0.189 84.429)"]
        CH5_L["--chart-5<br/>oklch(0.769 0.188 70.08)"]
    end
```

**Key Characteristics**:
- High lightness values (0.97-1.0) for backgrounds
- Low lightness values (0.145-0.205) for text
- Zero chroma (0) for neutral colors
- Positive chroma (0.07-0.245) for accent/chart colors

**Sources**: [website/src/styles/globals.css:192-225]()

## Dark Mode Variables

The `.dark` class selector overrides colors for dark mode:

```mermaid
graph LR
    subgraph "Core Colors"
        BG_D["--background<br/>oklch(0.145 0 0)<br/>Near black"]
        FG_D["--foreground<br/>oklch(0.985 0 0)<br/>Near white"]
    end
    
    subgraph "Component Colors"
        CARD_D["--card<br/>oklch(0.205 0 0)<br/>Dark gray"]
        POP_D["--popover<br/>oklch(0.269 0 0)<br/>Lighter gray"]
    end
    
    subgraph "State Colors"
        PRIM_D["--primary<br/>oklch(0.922 0 0)<br/>Light gray"]
        SEC_D["--secondary<br/>oklch(0.269 0 0)<br/>Dark gray"]
        MUTE_D["--muted<br/>oklch(0.269 0 0)<br/>Dark gray"]
        ACC_D["--accent<br/>oklch(0.371 0 0)<br/>Medium gray"]
    end
    
    subgraph "Functional Colors"
        DESTR_D["--destructive<br/>oklch(0.704 0.191 22.216)<br/>Red-orange"]
        BORDER_D["--border<br/>oklch(1 0 0 / 10%)<br/>Transparent white"]
    end
    
    subgraph "Chart Colors"
        CH1_D["--chart-1<br/>oklch(0.488 0.243 264.376)"]
        CH2_D["--chart-2<br/>oklch(0.696 0.17 162.48)"]
        CH3_D["--chart-3<br/>oklch(0.769 0.188 70.08)"]
        CH4_D["--chart-4<br/>oklch(0.627 0.265 303.9)"]
        CH5_D["--chart-5<br/>oklch(0.645 0.246 16.439)"]
    end
```

**Key Characteristics**:
- Low lightness values (0.145-0.371) for backgrounds
- High lightness values (0.922-0.985) for text
- Alpha transparency for borders (`oklch(1 0 0 / 10%)`)
- Inverted lightness compared to light mode

**Sources**: [website/src/styles/globals.css:227-259]()

## Color Inversion Pattern

The light/dark mode system follows a systematic color inversion pattern:

| Variable | Light Mode L | Dark Mode L | Relationship |
|----------|--------------|-------------|--------------|
| `--background` | 1.0 | 0.145 | Complete inversion |
| `--foreground` | 0.145 | 0.985 | Complete inversion |
| `--card` | 1.0 | 0.205 | Background variant |
| `--primary` | 0.205 | 0.922 | High contrast swap |
| `--secondary` | 0.97 | 0.269 | Background/surface swap |
| `--muted` | 0.97 | 0.269 | Background/surface swap |
| `--accent` | 0.97 | 0.371 | Background/surface swap |
| `--border` | 0.922 | 1.0 (10% alpha) | Subtle contrast |

**Sources**: [website/src/styles/globals.css:192-259]()

## Sidebar-Specific Variables

The system includes a dedicated set of variables for sidebar theming:

### Light Mode Sidebar

| Variable | Value | Purpose |
|----------|-------|---------|
| `--sidebar` | `oklch(0.985 0 0)` | Sidebar background |
| `--sidebar-foreground` | `oklch(0.145 0 0)` | Sidebar text |
| `--sidebar-primary` | `oklch(0.205 0 0)` | Sidebar primary elements |
| `--sidebar-primary-foreground` | `oklch(0.985 0 0)` | Primary element text |
| `--sidebar-accent` | `oklch(0.97 0 0)` | Sidebar accent elements |
| `--sidebar-accent-foreground` | `oklch(0.205 0 0)` | Accent element text |
| `--sidebar-border` | `oklch(0.922 0 0)` | Sidebar borders |
| `--sidebar-ring` | `oklch(0.708 0 0)` | Focus ring color |

### Dark Mode Sidebar

| Variable | Value | Purpose |
|----------|-------|---------|
| `--sidebar` | `oklch(0.205 0 0)` | Sidebar background |
| `--sidebar-foreground` | `oklch(0.985 0 0)` | Sidebar text |
| `--sidebar-primary` | `oklch(0.488 0.243 264.376)` | Purple accent |
| `--sidebar-primary-foreground` | `oklch(0.985 0 0)` | Primary element text |
| `--sidebar-accent` | `oklch(0.269 0 0)` | Sidebar accent elements |
| `--sidebar-accent-foreground` | `oklch(0.985 0 0)` | Accent element text |
| `--sidebar-border` | `oklch(1 0 0 / 10%)` | Transparent border |
| `--sidebar-ring` | `oklch(0.439 0 0)` | Focus ring color |

**Sources**: [website/src/styles/globals.css:217-224](), [website/src/styles/globals.css:251-258]()

## Border Radius Variable

The system defines a global border radius value:

```css
--radius: 0.625rem; /* 10px */
```

This variable is used consistently across components via Tailwind's `theme()` function or direct CSS reference. It provides a unified rounded corner aesthetic throughout the application.

**Sources**: [website/src/styles/globals.css:193]()

## Variable Usage in Components

CSS variables are referenced using the `hsl(var(--variable-name))` or `oklch(var(--variable-name))` pattern in custom styles and Tailwind utility classes:

```css
/* Direct usage in custom classes */
.hero-gradient {
  background: linear-gradient(
    135deg,
    hsl(var(--background)) 0%,
    hsl(var(--background) / 0.98) 25%,
    /* ... */
  );
}

/* Usage in comparison table header */
.comparison-table-header {
  background: linear-gradient(
    135deg,
    hsl(var(--card)) 0%,
    hsl(var(--muted) / 0.3) 100%
  );
}
```

**Sources**: [website/src/styles/globals.css:66-105]()

## Tailwind CSS Integration

The stylesheet integrates with Tailwind CSS through multiple mechanisms:

```mermaid
graph TD
    TWImport["@import tailwindcss<br/>Line 1"]
    TWSource["@source ../**/*.{ts,tsx}<br/>Line 4"]
    
    subgraph "Tailwind Processing"
        Scan["Component Scanning"]
        Utilities["Generate Utilities"]
        CSSVars["Access CSS Variables"]
    end
    
    subgraph "Custom Extensions"
        CustomClasses["Custom Utility Classes<br/>Lines 152-180"]
        ResponsiveVariants["Responsive Variants<br/>x:lg:, x:md:, x:max-md:"]
    end
    
    subgraph "Component Usage"
        TSXFiles["React Components<br/>*.tsx files"]
        ClassNames["className attributes"]
    end
    
    TWImport --> Scan
    TWSource --> Scan
    Scan --> Utilities
    Utilities --> CSSVars
    
    CustomClasses --> ResponsiveVariants
    ResponsiveVariants --> ClassNames
    
    Utilities --> ClassNames
    CSSVars --> ClassNames
    
    TSXFiles --> ClassNames
```

**Sources**: [website/src/styles/globals.css:1-4](), [website/src/styles/globals.css:152-180]()

### Custom Responsive Utilities

The stylesheet defines custom responsive utility classes with the `x:` prefix for Nextra theme compatibility:

| Utility Pattern | Breakpoint | Example |
|-----------------|------------|---------|
| `x:lg:*` | `width >= 64rem` | Large screens |
| `x:md:*` | Medium screens | Medium and up |
| `x:max-md:*` | `width < md` | Below medium |
| `x:max-sm:*` | `width < sm` | Below small |

These utilities use Tailwind's `@media` directive to apply styles conditionally based on viewport width.

**Sources**: [website/src/styles/globals.css:152-180]()

## Font Family Utility Classes

The stylesheet defines several font family utility classes for consistent typography:

| Class | Font Stack | Purpose |
|-------|------------|---------|
| `.terminal-text` | `"JetBrains Mono", "Fira Code", "Consolas", "Monaco", monospace` | Terminal/code display |
| `.code-font` | `"JetBrains Mono", "Fira Code", "Consolas", "Monaco", monospace` | Code blocks |
| `.monoton-font` | `"Monoton", monospace` | Display/hero text (0.1em letter-spacing) |
| `.orbitron-font` | `"Orbitron", sans-serif` | UI headings (0.05em letter-spacing) |

**Note**: The `Monoton` and `Orbitron` fonts are loaded dynamically via the `FontLoader` component (see [Font Loading System](#3.2)), while `JetBrains Mono` and `Fira Code` are imported directly from Google Fonts at line 7.

**Sources**: [website/src/styles/globals.css:23-43](), [website/src/styles/globals.css:7]()

## Animation Keyframes

The stylesheet defines a cursor blink animation for terminal aesthetic:

```css
@keyframes cursor-blink {
  0%, 50% { opacity: 1; }
  51%, 100% { opacity: 0; }
}
```

Applied via the `.terminal-cursor` utility class, this creates a 1-second infinite blinking effect suitable for terminal-style interfaces.

**Sources**: [website/src/styles/globals.css:12-25]()

## Integration with Layout System

The global stylesheet is loaded into the application through the root layout:

```mermaid
graph TD
    LayoutTSX["app/layout.tsx<br/>RootLayout Component"]
    NextraImport["import nextra-theme-docs/style.css<br/>Line 6"]
    GlobalsCSS["src/styles/globals.css<br/>Imported by Nextra"]
    
    HTMLElement["<html suppressHydrationWarning>"]
    HeadComponent["<Head> Component<br/>Theme color config"]
    BodyElement["<body>"]
    FontLoaderComp["<FontLoader /><br/>Client-side font injection"]
    Children["children prop<br/>Page content"]
    
    LayoutTSX --> HTMLElement
    HTMLElement --> HeadComponent
    HTMLElement --> BodyElement
    BodyElement --> FontLoaderComp
    BodyElement --> Children
    
    NextraImport -.->|Includes| GlobalsCSS
    GlobalsCSS -.->|Styles apply to| BodyElement
    
    HeadComponent -.->|Theme config| CSSVars["CSS Variables<br/>--background, etc."]
```

The `Head` component from Nextra configures theme colors based on the CSS variables:

```typescript
<Head
  color={{
    hue: { dark: 248, light: 248 },
    saturation: { dark: 74, light: 74 },
  }}
/>
```

This sets meta theme-color tags for browser UI theming on mobile devices.

**Sources**: [website/app/layout.tsx:1-57](), [website/app/layout.tsx:38-46]()

## Theme Color Configuration

The `Head` component configuration at [website/app/layout.tsx:43-46]() sets consistent hue (248°) and saturation (74%) for both light and dark modes. This corresponds to a purple hue, aligning with the Claude-inspired purple theme used throughout the marketing components.

The values translate to:
- **Hue 248°**: Purple color range in the HSL color wheel
- **Saturation 74%**: Vibrant but not oversaturated
- **Applied to**: Browser chrome, mobile Safari address bar, Android system UI

**Sources**: [website/app/layout.tsx:43-46]()

## Summary

The global styles and CSS variables system provides:

1. **Layered CSS imports**: Framework (Tailwind, Nextra) → External fonts → Custom definitions
2. **OKLCH color system**: Perceptually uniform colors with systematic light/dark mode inversion
3. **Semantic variable naming**: Purpose-based names (`--primary`, `--card`) rather than color names
4. **Complete theme coverage**: Background, foreground, components, states, borders, charts, sidebar
5. **Tailwind integration**: Custom utilities, responsive variants, and variable-based theming
6. **Font utilities**: Terminal/code fonts (JetBrains Mono, Fira Code) and display fonts (Monoton, Orbitron)
7. **Animation support**: Cursor blink and terminal aesthetic effects

The system is designed for maintainability through CSS variables, allowing theme changes without modifying component code, and ensuring consistent visual identity across the documentation site.

**Sources**: [website/src/styles/globals.css:1-260](), [website/app/layout.tsx:1-57]()

---

# Page: Font Loading System

# Font Loading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/app/layout.tsx](website/app/layout.tsx)
- [website/mdx-components.tsx](website/mdx-components.tsx)
- [website/public/fonts/Monoton/Monoton-Regular.ttf](website/public/fonts/Monoton/Monoton-Regular.ttf)
- [website/public/fonts/Monoton/OFL.txt](website/public/fonts/Monoton/OFL.txt)
- [website/src/components/font-loader.tsx](website/src/components/font-loader.tsx)
- [website/src/styles/globals.css](website/src/styles/globals.css)

</details>



## Purpose and Scope

This document describes the font loading mechanism in the Qwen Code documentation website, including dynamic client-side injection of local font files, environment-aware asset path handling, and integration with the global stylesheet. The system ensures that custom display fonts (Monoton, Orbitron) are loaded asynchronously on the client side while monospace fonts (JetBrains Mono, Fira Code) are imported statically from Google Fonts.

For information about other styling aspects including global CSS variables and theme configuration, see [Global Styles and CSS Variables](#3.1). For custom CSS classes and UI styles, see [Custom UI Styles](#3.3).

## Architecture Overview

The font loading system uses a hybrid approach: static imports for terminal/code fonts and dynamic client-side injection for display fonts. This strategy optimizes performance by loading essential code fonts immediately while deferring decorative fonts.

```mermaid
graph TB
    RootLayout["RootLayout Component<br/>(app/layout.tsx)"]
    FontLoader["FontLoader Component<br/>(src/components/font-loader.tsx)"]
    GlobalCSS["Global CSS<br/>(src/styles/globals.css)"]
    
    subgraph "Static Font Loading"
        GoogleFonts["Google Fonts API"]
        JetBrainsMono["JetBrains Mono"]
        FiraCode["Fira Code"]
    end
    
    subgraph "Dynamic Font Loading"
        UseEffect["useEffect Hook"]
        EnvDetection["Environment Detection<br/>(NODE_ENV)"]
        FontStyles["CSS @font-face Rules"]
        StyleElement["<style> Element Injection"]
    end
    
    subgraph "Font Assets"
        MonotonTTF["Monoton-Regular.ttf"]
        OrbitronVariable["Orbitron-VariableFont_wght.ttf"]
        OrbitronStatic["Orbitron Static Weights<br/>(400-900)"]
    end
    
    subgraph "CSS Classes"
        TerminalText[".terminal-text"]
        CodeFont[".code-font"]
        MonotonFont[".monoton-font"]
        OrbitronFont[".orbitron-font"]
    end
    
    RootLayout -->|renders| FontLoader
    RootLayout -->|imports| GlobalCSS
    
    GlobalCSS -->|@import url| GoogleFonts
    GoogleFonts --> JetBrainsMono
    GoogleFonts --> FiraCode
    
    FontLoader --> UseEffect
    UseEffect --> EnvDetection
    EnvDetection -->|production: /qwen-code-docs| FontStyles
    EnvDetection -->|development: ""| FontStyles
    FontStyles --> StyleElement
    StyleElement -->|document.head.appendChild| Browser["Browser DOM"]
    
    FontStyles -->|references| MonotonTTF
    FontStyles -->|references| OrbitronVariable
    FontStyles -->|references| OrbitronStatic
    
    GlobalCSS --> TerminalText
    GlobalCSS --> CodeFont
    GlobalCSS --> MonotonFont
    GlobalCSS --> OrbitronFont
    
    JetBrainsMono -.->|used by| TerminalText
    FiraCode -.->|used by| CodeFont
    MonotonTTF -.->|used by| MonotonFont
    OrbitronVariable -.->|used by| OrbitronFont
```

**Sources:** [website/app/layout.tsx:1-57](), [website/src/components/font-loader.tsx:1-96](), [website/src/styles/globals.css:1-260]()

## Font Assets

The system uses four primary fonts, divided into two categories:

| Font Family | Category | Source | Purpose | Weights Available |
|-------------|----------|--------|---------|-------------------|
| **Monoton** | Display | Local TTF | Hero section, decorative headings | Regular only |
| **Orbitron** | Display | Local TTF (Variable + Static) | UI elements, branding | 400, 500, 600, 700, 800, 900 + Variable |
| **JetBrains Mono** | Monospace | Google Fonts | Code blocks, terminal text | 100-800 (regular + italic) |
| **Fira Code** | Monospace | Google Fonts | Alternative code font | 300-700 |

### Monoton

Monoton is a display typeface with a retro, inline design. It is licensed under the SIL Open Font License (OFL) 1.1.

**Files:**
- Font file: [website/public/fonts/Monoton/Monoton-Regular.ttf]()
- License: [website/public/fonts/Monoton/OFL.txt:1-95]()

**Copyright:** Copyright (c) 2011 by vernon adams, with Reserved Font Names "Monoton"

### Orbitron

Orbitron is a geometric sans-serif typeface inspired by science fiction. The system loads both a variable font for modern browsers and static weight files for broader compatibility.

**Files:**
- Variable font: `website/public/fonts/Orbitron/Orbitron-VariableFont_wght.ttf`
- Static weights: `website/public/fonts/Orbitron/static/Orbitron-{Regular,Medium,SemiBold,Bold,ExtraBold,Black}.ttf`

**Sources:** [website/src/components/font-loader.tsx:22-76]()

## Environment-Aware Asset Paths

The font loading system adjusts asset paths based on the deployment environment to accommodate GitHub Pages' base path requirements.

```mermaid
graph LR
    ProcessEnv["process.env.NODE_ENV"]
    
    subgraph "Path Resolution"
        IsProd{"NODE_ENV === 'production'?"}
        ProdPath["fontPrefix = '/qwen-code-docs'"]
        DevPath["fontPrefix = ''"]
    end
    
    subgraph "URL Construction"
        FontURL["url('${fontPrefix}/fonts/...')"]
    end
    
    ProcessEnv --> IsProd
    IsProd -->|Yes| ProdPath
    IsProd -->|No| DevPath
    ProdPath --> FontURL
    DevPath --> FontURL
    
    FontURL -->|Production| ProdURL["'/qwen-code-docs/fonts/Monoton/...'"]
    FontURL -->|Development| DevURL["'/fonts/Monoton/...'"]
```

This environment detection ensures fonts load correctly both during local development and when deployed to GitHub Pages at the `/qwen-code-docs` subdirectory.

**Sources:** [website/src/components/font-loader.tsx:5-8]()

## Dynamic Font Injection with FontLoader Component

The `FontLoader` component dynamically injects `@font-face` rules into the document at runtime using React's `useEffect` hook.

### Component Structure

```mermaid
graph TB
    FontLoaderComponent["FontLoader Component"]
    
    subgraph "useEffect Lifecycle"
        MountPhase["Component Mount"]
        EnvCheck["Check NODE_ENV"]
        CreateStyle["Create fontStyles String"]
        CreateElement["document.createElement('style')"]
        SetContent["style.textContent = fontStyles"]
        SetID["style.id = 'dynamic-fonts'"]
        AppendToHead["document.head.appendChild(style)"]
        CleanupFn["Cleanup Function"]
        RemoveElement["Remove style element"]
    end
    
    FontLoaderComponent --> MountPhase
    MountPhase --> EnvCheck
    EnvCheck --> CreateStyle
    CreateStyle --> CreateElement
    CreateElement --> SetContent
    SetContent --> SetID
    SetID --> AppendToHead
    
    FontLoaderComponent -.->|unmount| CleanupFn
    CleanupFn --> RemoveElement
    
    CreateStyle -->|generates| FontFace1["@font-face for Monoton"]
    CreateStyle -->|generates| FontFace2["@font-face for Orbitron Variable"]
    CreateStyle -->|generates| FontFace3["@font-face for Orbitron-Regular"]
    CreateStyle -->|generates| FontFace4["@font-face for Orbitron-Medium"]
    CreateStyle -->|generates| FontFace5["@font-face for Orbitron-SemiBold"]
    CreateStyle -->|generates| FontFace6["@font-face for Orbitron-Bold"]
    CreateStyle -->|generates| FontFace7["@font-face for Orbitron-ExtraBold"]
    CreateStyle -->|generates| FontFace8["@font-face for Orbitron-Black"]
```

### Implementation Details

The component performs the following operations:

1. **Environment Detection** [website/src/components/font-loader.tsx:6-8](): Determines the appropriate asset prefix
2. **Font Style Generation** [website/src/components/font-loader.tsx:11-77](): Creates CSS `@font-face` rules for each font file
3. **Style Element Creation** [website/src/components/font-loader.tsx:80-83](): Injects a `<style>` element with id `dynamic-fonts`
4. **Cleanup** [website/src/components/font-loader.tsx:86-91](): Removes the style element on component unmount

The component returns `null` since it renders no visible content [website/src/components/font-loader.tsx:94]().

### Font-Face Declarations

The generated CSS includes:

- **Monoton**: Single `@font-face` with `font-display: swap` [website/src/components/font-loader.tsx:13-19]()
- **Orbitron Variable**: TrueType variations format with weight range 400-900 [website/src/components/font-loader.tsx:22-28]()
- **Orbitron Static**: Six separate `@font-face` declarations for weights 400, 500, 600, 700, 800, 900 [website/src/components/font-loader.tsx:30-76]()

**Sources:** [website/src/components/font-loader.tsx:1-96]()

## Integration with RootLayout

The `FontLoader` component is integrated into the application root layout, ensuring fonts are loaded on every page.

```mermaid
graph TB
    HTML["<html suppressHydrationWarning>"]
    Head["<Head> (Nextra)"]
    Body["<body>"]
    FontLoader["<FontLoader />"]
    Children["children prop"]
    
    HTML --> Head
    HTML --> Body
    Body --> FontLoader
    Body --> Children
    
    Head -.->|configures| ThemeColors["Theme colors<br/>hue: 248, saturation: 74"]
    FontLoader -.->|injects| DynamicFonts["Dynamic font styles"]
```

The `FontLoader` is rendered as the first child within the `<body>` element, before the main application content [website/app/layout.tsx:48-50](). This ensures fonts are available before the page renders.

**Sources:** [website/app/layout.tsx:35-54]()

## Static Font Loading via Google Fonts

Monospace fonts are loaded statically through an `@import` statement in the global CSS, ensuring they're available immediately for code rendering.

```css
@import url("https://fonts.googleapis.com/css2?family=JetBrains+Mono:ital,wght@0,100..800;1,100..800&family=Fira+Code:wght@300..700&display=swap");
```

**Sources:** [website/src/styles/globals.css:7]()

## CSS Font Classes

The global stylesheet defines CSS classes that apply the loaded fonts to UI elements:

| Class | Font Family | Additional Styles | Usage |
|-------|-------------|-------------------|-------|
| `.terminal-text` | JetBrains Mono, Fira Code, Consolas, Monaco, monospace | None | Terminal-style text, command examples |
| `.code-font` | JetBrains Mono, Fira Code, Consolas, Monaco, monospace | None | Code blocks, inline code |
| `.monoton-font` | Monoton, monospace | `letter-spacing: 0.1em` | Hero section, large decorative text |
| `.orbitron-font` | Orbitron, sans-serif | `letter-spacing: 0.05em` | UI elements, branding |

### Font Class Definitions

```css
.terminal-text {
  font-family: "JetBrains Mono", "Fira Code", "Consolas", "Monaco", monospace;
}

.code-font {
  font-family: "JetBrains Mono", "Fira Code", "Consolas", "Monaco", monospace;
}

.monoton-font {
  font-family: "Monoton", monospace;
  letter-spacing: 0.1em;
}

.orbitron-font {
  font-family: "Orbitron", sans-serif;
  letter-spacing: 0.05em;
}
```

**Sources:** [website/src/styles/globals.css:23-43]()

## Font Loading Flow

The complete font loading sequence from application start to rendered content:

```mermaid
sequenceDiagram
    participant Browser
    participant RootLayout
    participant FontLoader
    participant GlobalCSS
    participant GoogleFonts
    participant LocalFonts
    participant DOM
    
    Browser->>RootLayout: Initial page load
    RootLayout->>GlobalCSS: Import globals.css
    GlobalCSS->>GoogleFonts: @import JetBrains Mono, Fira Code
    GoogleFonts-->>Browser: Download monospace fonts
    
    RootLayout->>FontLoader: Render component
    FontLoader->>FontLoader: useEffect(() => {...}, [])
    FontLoader->>FontLoader: Check process.env.NODE_ENV
    FontLoader->>FontLoader: Set fontPrefix
    FontLoader->>FontLoader: Generate fontStyles string
    FontLoader->>DOM: createElement('style')
    FontLoader->>DOM: Set textContent with @font-face rules
    FontLoader->>DOM: Set id='dynamic-fonts'
    FontLoader->>DOM: appendChild(style)
    
    Browser->>LocalFonts: Request Monoton-Regular.ttf
    Browser->>LocalFonts: Request Orbitron fonts
    LocalFonts-->>Browser: Download display fonts
    
    Note over Browser,DOM: Fonts now available for rendering
    Browser->>DOM: Apply .monoton-font, .orbitron-font classes
    DOM-->>Browser: Render with custom fonts
```

**Sources:** [website/app/layout.tsx:35-54](), [website/src/components/font-loader.tsx:4-92](), [website/src/styles/globals.css:1-43]()

## Font Display Strategy

All fonts use `font-display: swap` [website/src/components/font-loader.tsx:18,27,35,43,51,59,67,75](), which instructs the browser to:

1. **Block period**: Render invisible text for a short period (typically 100ms)
2. **Swap period**: If the font hasn't loaded, render with a fallback font
3. **Font loads**: Swap to the custom font when it becomes available

This prevents flash of invisible text (FOIT) and ensures content remains readable during font loading.

## Environment Behavior Summary

| Environment | Asset Prefix | Font URLs |
|-------------|--------------|-----------|
| **Development** | `""` (empty) | `/fonts/Monoton/...`, `/fonts/Orbitron/...` |
| **Production** | `/qwen-code-docs` | `/qwen-code-docs/fonts/Monoton/...`, `/qwen-code-docs/fonts/Orbitron/...` |

This configuration is consistent with other asset handling in the system, as documented in the MDX components that also use environment-aware paths (see [website/mdx-components.tsx:9-16]()).

**Sources:** [website/src/components/font-loader.tsx:6-8](), [website/mdx-components.tsx:9-16]()

---

# Page: Custom UI Styles

# Custom UI Styles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/app/layout.tsx](website/app/layout.tsx)
- [website/src/components/font-loader.tsx](website/src/components/font-loader.tsx)
- [website/src/styles/globals.css](website/src/styles/globals.css)

</details>



This document details the custom CSS classes and visual styling patterns defined in the Qwen Code documentation website. These styles provide terminal-inspired aesthetics, gradient effects, button styles, and component-specific styling that extends beyond the base Tailwind CSS and Nextra theme.

For information about the CSS variable system and color theming, see [Global Styles and CSS Variables](#3.1). For font loading mechanisms, see [Font Loading System](#3.2). For marketing component implementations that use these styles, see [Marketing Components](#5.2).

## Style Categories Overview

The custom UI styles in [website/src/styles/globals.css:11-150]() are organized into several functional categories that support the website's terminal-inspired and modern design aesthetic.

### Style Organization

```mermaid
graph TB
    subgraph "globals.css Structure"
        Imports["Imports Layer<br/>Tailwind, tw-animate-css, Nextra"]
        Animations["Animation Definitions<br/>@keyframes cursor-blink"]
        Terminal["Terminal Aesthetic<br/>.terminal-*, .code-font, .scanlines"]
        Fonts["Font Utility Classes<br/>.monoton-font, .orbitron-font"]
        Gradients["Gradient Styles<br/>.gradient-text, .gradient-text-accent"]
        Effects["Visual Effects<br/>.terminal-glow, .hero-gradient"]
        Buttons["Button Styles<br/>.btn-primary-gradient"]
        Tables["Comparison Tables<br/>.comparison-table-*"]
        Badges["Feature Badges<br/>.feature-badge-*"]
        Responsive["Responsive Utilities<br/>.x:lg:*, .x:md:*, .x:max-*"]
        Variables["CSS Variables<br/>:root, .dark"]
    end
    
    Imports --> Animations
    Animations --> Terminal
    Terminal --> Fonts
    Fonts --> Gradients
    Gradients --> Effects
    Effects --> Buttons
    Buttons --> Tables
    Tables --> Badges
    Badges --> Responsive
    Responsive --> Variables
    
    style Terminal fill:#8b5cf6,color:#fff
    style Gradients fill:#7c3aed,color:#fff
    style Buttons fill:#6d28d9,color:#fff
```

**Sources:** [website/src/styles/globals.css:1-259]()

### Style Usage in Components

```mermaid
graph LR
    subgraph "Custom Classes"
        TerminalClasses[".terminal-cursor<br/>.terminal-text<br/>.terminal-glow<br/>.scanlines"]
        GradientClasses[".gradient-text<br/>.gradient-text-accent<br/>.hero-gradient"]
        ButtonClasses[".btn-primary-gradient"]
        TableClasses[".comparison-table<br/>.comparison-table-header<br/>.comparison-table-row"]
        FontClasses[".monoton-font<br/>.orbitron-font<br/>.code-font"]
        BadgeClasses[".feature-badge-qwen<br/>.feature-badge-claude"]
    end
    
    subgraph "Components"
        HeroSection["HeroSection<br/>Landing page hero"]
        FeaturesSection["FeaturesSection<br/>Feature cards"]
        ComparisonSection["ComparisonSection<br/>Feature comparison"]
        CTASection["CTASection<br/>Call-to-action"]
        UsageExamples["UsageExamples<br/>Code examples"]
        CustomNavbar["CustomNavbar<br/>Navigation bar"]
    end
    
    TerminalClasses --> UsageExamples
    TerminalClasses --> HeroSection
    GradientClasses --> HeroSection
    GradientClasses --> FeaturesSection
    ButtonClasses --> CTASection
    ButtonClasses --> HeroSection
    TableClasses --> ComparisonSection
    FontClasses --> HeroSection
    FontClasses --> CustomNavbar
    BadgeClasses --> ComparisonSection
    
    style TerminalClasses fill:#8b5cf6,color:#fff
    style GradientClasses fill:#7c3aed,color:#fff
```

**Sources:** [website/src/styles/globals.css:11-150]()

## Terminal Aesthetic Styles

The terminal aesthetic styles provide a retro computing visual theme with animated cursors, monospace fonts, glow effects, and scanlines.

### Terminal Animation System

| Class Name | Purpose | Animation Details |
|------------|---------|-------------------|
| `.terminal-cursor` | Blinking cursor effect | 1s infinite blink using `cursor-blink` keyframes |
| `.terminal-text` | Terminal-style text | JetBrains Mono/Fira Code font stack |
| `.code-font` | Code block styling | Same monospace font stack |
| `.terminal-glow` | Purple glow effect | Triple text-shadow at 5px, 10px, 15px |
| `.scanlines` | CRT scanline overlay | Pseudo-element with gradient overlay |

The cursor animation is defined as a keyframe that toggles opacity:

[website/src/styles/globals.css:12-25]()

```css
@keyframes cursor-blink {
  0%, 50% { opacity: 1; }
  51%, 100% { opacity: 0; }
}

.terminal-cursor {
  animation: cursor-blink 1s infinite;
}
```

The terminal font classes use a fallback chain prioritizing modern coding fonts:

[website/src/styles/globals.css:27-33]()

```css
.terminal-text, .code-font {
  font-family: "JetBrains Mono", "Fira Code", "Consolas", "Monaco", monospace;
}
```

### Scanline Effect

The scanline effect creates a subtle CRT monitor aesthetic using a pseudo-element with a repeating gradient pattern:

[website/src/styles/globals.css:138-150]()

The effect uses:
- Absolute positioning to cover the parent element
- Linear gradient with 50% transparent, 51% purple-tinted overlay
- 2px background size for fine scanline pattern
- `pointer-events: none` to avoid blocking interactions
- `z-index: 1` for proper layering

**Sources:** [website/src/styles/globals.css:11-150]()

## Font Utility Classes

Font utility classes provide quick access to the custom typefaces loaded by the system.

### Font Class Definitions

| Class Name | Font Family | Letter Spacing | Use Case |
|------------|-------------|----------------|----------|
| `.monoton-font` | Monoton | 0.1em | Display headings, logos |
| `.orbitron-font` | Orbitron | 0.05em | UI text, subheadings |
| `.terminal-text` | JetBrains Mono/Fira Code | Default | Terminal output |
| `.code-font` | JetBrains Mono/Fira Code | Default | Code blocks |

Implementation:

[website/src/styles/globals.css:35-43]()

```css
.monoton-font {
  font-family: "Monoton", monospace;
  letter-spacing: 0.1em;
}

.orbitron-font {
  font-family: "Orbitron", sans-serif;
  letter-spacing: 0.05em;
}
```

These classes reference fonts loaded dynamically via the `FontLoader` component (see [Font Loading System](#3.2)) or imported from Google Fonts for the monospace fonts.

**Sources:** [website/src/styles/globals.css:35-43]()

## Gradient Text Styles

Gradient text styles implement the modern purple and orange color scheme inspired by Claude Code.

### Gradient Implementation

```mermaid
graph TD
    subgraph "Gradient Classes"
        Primary[".gradient-text<br/>Purple gradient"]
        Accent[".gradient-text-accent<br/>Orange gradient"]
    end
    
    subgraph "CSS Technique"
        LinearGradient["linear-gradient()"]
        BackgroundClip["background-clip: text"]
        TextFill["-webkit-text-fill-color: transparent"]
    end
    
    subgraph "Color Stops"
        PurpleStops["135deg<br/>#8b5cf6 → #7c3aed → #6d28d9"]
        OrangeStops["135deg<br/>#f59e0b → #f97316 → #ea580c"]
    end
    
    Primary --> LinearGradient
    Accent --> LinearGradient
    LinearGradient --> BackgroundClip
    BackgroundClip --> TextFill
    
    Primary -.-> PurpleStops
    Accent -.-> OrangeStops
    
    style Primary fill:#8b5cf6,color:#fff
    style Accent fill:#f97316,color:#fff
```

### Primary Purple Gradient

[website/src/styles/globals.css:45-51]()

```css
.gradient-text {
  background: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 50%, #6d28d9 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}
```

Color progression: Light purple → Medium purple → Dark purple

### Accent Orange Gradient

[website/src/styles/globals.css:53-58]()

```css
.gradient-text-accent {
  background: linear-gradient(135deg, #f59e0b 0%, #f97316 50%, #ea580c 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}
```

Color progression: Amber → Orange → Dark orange

Both gradients use the `background-clip: text` technique to apply the gradient as a text fill, creating eye-catching headings and highlighted text.

**Sources:** [website/src/styles/globals.css:45-58]()

## Visual Effects

### Terminal Glow Effect

The terminal glow effect creates a purple neon-like glow around text:

[website/src/styles/globals.css:60-63]()

```css
.terminal-glow {
  text-shadow: 0 0 5px #8b5cf6, 0 0 10px #8b5cf6, 0 0 15px #8b5cf6;
}
```

Uses three layers of purple text-shadow at increasing blur radii (5px, 10px, 15px) to create a soft glow effect.

### Hero Gradient Background

[website/src/styles/globals.css:65-75]()

The hero gradient creates a subtle purple accent in the background:

```css
.hero-gradient {
  background: linear-gradient(
    135deg,
    hsl(var(--background)) 0%,
    hsl(var(--background) / 0.98) 25%,
    hsl(262 75% 50% / 0.03) 50%,
    hsl(var(--background) / 0.98) 75%,
    hsl(var(--background)) 100%
  );
}
```

This gradient:
- Uses CSS custom properties for theme-aware background colors
- Injects a subtle purple tint (hsl 262° with 3% opacity) at the center
- Creates a radial-like effect through the diagonal gradient

**Sources:** [website/src/styles/globals.css:60-75]()

## Button Styles

Claude Code-inspired button styles with gradient backgrounds and hover effects.

### Primary Gradient Button

```mermaid
graph LR
    subgraph "Button States"
        Default[".btn-primary-gradient<br/>Default State"]
        Hover[".btn-primary-gradient:hover<br/>Hover State"]
    end
    
    subgraph "Default Styling"
        DefaultGrad["gradient: #8b5cf6 → #7c3aed"]
        NoBorder["border: none"]
        Transition["transition: all 0.3s ease"]
    end
    
    subgraph "Hover Styling"
        HoverGrad["gradient: #7c3aed → #6d28d9"]
        Transform["translateY(-1px)"]
        Shadow["box-shadow: 0 10px 25px rgba(139, 92, 246, 0.3)"]
    end
    
    Default --> DefaultGrad
    Default --> NoBorder
    Default --> Transition
    
    Hover --> HoverGrad
    Hover --> Transform
    Hover --> Shadow
    
    style Default fill:#8b5cf6,color:#fff
    style Hover fill:#7c3aed,color:#fff
```

Implementation:

[website/src/styles/globals.css:77-88]()

```css
.btn-primary-gradient {
  background: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%);
  border: none;
  transition: all 0.3s ease;
}

.btn-primary-gradient:hover {
  background: linear-gradient(135deg, #7c3aed 0%, #6d28d9 100%);
  transform: translateY(-1px);
  box-shadow: 0 10px 25px rgba(139, 92, 246, 0.3);
}
```

Button characteristics:
- **Default**: Light to medium purple gradient
- **Hover**: Darker purple gradient with lift effect
- **Animation**: Smooth 0.3s transition between states
- **Shadow**: Purple glow on hover with 30% opacity

**Sources:** [website/src/styles/globals.css:77-88]()

## Comparison Table Styles

Comprehensive styling system for feature comparison tables used in the `ComparisonSection` component.

### Table Component Hierarchy

```mermaid
graph TD
    Table[".comparison-table<br/>Root container"]
    Header[".comparison-table-header<br/>Header row"]
    CategoryHeader[".comparison-category-header<br/>Category dividers"]
    Row[".comparison-table-row<br/>Data rows"]
    BadgeQwen[".feature-badge-qwen<br/>Qwen feature status"]
    BadgeClaude[".feature-badge-claude<br/>Claude feature status"]
    
    Table --> Header
    Table --> CategoryHeader
    Table --> Row
    Row --> BadgeQwen
    Row --> BadgeClaude
    
    style Table fill:#8b5cf6,color:#fff
    style BadgeQwen fill:#7c3aed,color:#fff
    style BadgeClaude fill:#f97316,color:#fff
```

### Table Structure Styles

| Class | Purpose | Key Properties |
|-------|---------|----------------|
| `.comparison-table` | Root table container | Border radius, overflow hidden, box-shadow |
| `.comparison-table-header` | Header gradient background | Purple gradient using CSS variables |
| `.comparison-table-row` | Interactive row styling | Hover background transition |
| `.comparison-category-header` | Section dividers | Stronger background gradient, bold text |

[website/src/styles/globals.css:90-123]()

```css
.comparison-table {
  border-radius: 1rem;
  overflow: hidden;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1),
    0 2px 4px -1px rgba(0, 0, 0, 0.06);
}

.comparison-table-header {
  background: linear-gradient(
    135deg,
    hsl(var(--card)) 0%,
    hsl(var(--muted) / 0.3) 100%
  );
  border-bottom: 1px solid hsl(var(--border));
}

.comparison-table-row {
  transition: background-color 0.15s ease-in-out;
}

.comparison-table-row:hover {
  background-color: hsl(var(--muted) / 0.05);
}
```

### Feature Badge Styles

[website/src/styles/globals.css:125-136]()

Feature badges use brand-color gradients to indicate product-specific features:

**Qwen Badge:**
```css
.feature-badge-qwen {
  background: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%);
  color: white;
  font-weight: 500;
}
```

**Claude Badge:**
```css
.feature-badge-claude {
  background: linear-gradient(135deg, #f97316 0%, #ea580c 100%);
  color: white;
  font-weight: 500;
}
```

**Sources:** [website/src/styles/globals.css:90-136]()

## Responsive Utility Classes

Custom responsive utilities using Nextra's prefix convention for documentation-specific breakpoints.

### Breakpoint System

[website/src/styles/globals.css:152-180]()

The responsive classes use the `.x:` prefix and target specific breakpoints:

| Prefix | Breakpoint | Usage |
|--------|------------|-------|
| `.x:lg:*` | `width >= 64rem` | Large desktop layouts |
| `.x:md:*` | Medium | Tablet layouts |
| `.x:max-md:*` | Max medium | Mobile optimization |
| `.x:max-sm:*` | Max small | Small mobile devices |

Example utilities include:
- `.x:lg:-translate-y-1/2` - Vertical centering
- `.x:md:hidden` - Hide on medium screens
- `.x:max-md:sticky` - Sticky positioning on mobile
- `.x:md:w-64` - Fixed width on medium+

These classes integrate with Nextra's layout system and are used for sidebar, navigation, and content responsive behavior.

**Sources:** [website/src/styles/globals.css:152-180]()

## Integration with Layout System

The custom UI styles integrate with the root layout through the global CSS import:

```mermaid
graph LR
    RootLayout["RootLayout Component<br/>app/layout.tsx"]
    NextraStyle["nextra-theme-docs/style.css"]
    GlobalCSS["src/styles/globals.css"]
    CustomStyles["Custom UI Classes"]
    
    RootLayout -->|imports| NextraStyle
    RootLayout -->|imports| GlobalCSS
    GlobalCSS -->|defines| CustomStyles
    
    style RootLayout fill:#8b5cf6,color:#fff
    style GlobalCSS fill:#7c3aed,color:#fff
```

In [website/app/layout.tsx:6](), the Nextra theme styles are imported, which are then extended by the custom styles in `globals.css`.

### Usage Pattern

1. **Global Import**: Styles loaded at root layout level
2. **Component Application**: Marketing and documentation components apply custom classes
3. **Theme Integration**: Custom classes use CSS variables from theme system (see [Global Styles and CSS Variables](#3.1))
4. **Responsive Behavior**: Custom responsive utilities adapt to Nextra's breakpoint system

**Sources:** [website/app/layout.tsx:1-56](), [website/src/styles/globals.css:1-259]()

---

# Page: Multi-Language Content System

# Multi-Language Content System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [translator/nextra-template/next.config.mjs](translator/nextra-template/next.config.mjs)
- [website/.env.example](website/.env.example)
- [website/app/[lang]/[[...mdxPath]]/index.css](website/app/[lang]/[[...mdxPath]]/index.css)
- [website/app/[lang]/[[...mdxPath]]/page.jsx](website/app/[lang]/[[...mdxPath]]/page.jsx)
- [website/app/[lang]/layout.tsx](website/app/[lang]/layout.tsx)
- [website/middleware.ts](website/middleware.ts)
- [website/next-env.d.ts](website/next-env.d.ts)
- [website/next.config.mjs](website/next.config.mjs)

</details>



## Purpose and Scope

This document describes the internationalization (i18n) architecture that enables the Qwen Code documentation website to serve content in 6 languages: English (en), Chinese (zh), German (de), French (fr), Russian (ru), and Japanese (ja). The system handles language detection, routing, content organization, MDX rendering, and static site generation for all language variants.

For information about styling and theme variables, see [Styling and Theming System](#3). For details on MDX component customization beyond language handling, see [MDX Components](#5.4). For the build and deployment process, see [Build and Deployment](#6).

---

## Language Routing Architecture

The multi-language routing system is built on Next.js App Router's dynamic route segments combined with Nextra's locale middleware. The core routing pattern uses `[lang]` as the first segment of all documentation URLs.

### URL Structure

All documentation pages follow the URL pattern: `/{lang}/[[...mdxPath]]`, where:
- `{lang}` is one of the 6 supported locale codes: `en`, `zh`, `de`, `fr`, `ru`, `ja`
- `[[...mdxPath]]` is an optional catch-all route for the documentation path

Example URLs:
- `/en/` - English homepage
- `/zh/cli/configuration/` - Chinese CLI configuration page
- `/de/tools/file-system/` - German file system tools page

### Route Configuration

The i18n configuration is defined in [website/next.config.mjs:19-22]():

```javascript
i18n: {
  locales: ["en", "zh", "de", "fr", "ru", "ja"],
  defaultLocale: "en",
}
```

The Nextra integration is configured with [website/next.config.mjs:9]():

```javascript
unstable_shouldAddLocaleToLinks: true
```

This ensures that Nextra automatically prefixes all internal links with the current locale.

**Sources:** [website/next.config.mjs:1-31]()

---

## Middleware Integration

The language routing relies on Nextra's built-in locale middleware, which is exported directly in [website/middleware.ts:1]():

```typescript
export { middleware } from 'nextra/locales'
```

### Middleware Behavior

The `nextra/locales` middleware:
1. Intercepts all incoming requests matching the configured pattern
2. Extracts the `lang` parameter from the URL
3. Sets up locale context for the request
4. Handles redirects for missing locale prefixes (redirects to default locale)

The middleware matcher configuration [website/middleware.ts:5-7]() excludes internal Next.js routes and static assets:

```typescript
matcher: [
  '/((?!api|_next/static|_next/image|favicon.ico|icon.svg|apple-icon.png|manifest|_pagefind).*)'
]
```

**Diagram: Language Routing Flow**

```mermaid
graph TD
    Request["Incoming HTTP Request<br/>/zh/cli/configuration"]
    Middleware["nextra/locales middleware<br/>website/middleware.ts"]
    ExtractLang["Extract lang parameter<br/>lang = 'zh'"]
    LanguageLayout["LanguageLayout component<br/>app/[lang]/layout.tsx"]
    GetPageMap["getPageMap function<br/>Fetch /zh navigation"]
    PageComponent["Page component<br/>app/[lang]/[[...mdxPath]]/page.jsx"]
    ImportPage["importPage function<br/>Load zh/cli/configuration.md"]
    Render["Render MDX with locale context"]
    
    Request --> Middleware
    Middleware --> ExtractLang
    ExtractLang --> LanguageLayout
    LanguageLayout --> GetPageMap
    LanguageLayout --> PageComponent
    PageComponent --> ImportPage
    ImportPage --> Render
```

**Sources:** [website/middleware.ts:1-8]()

---

## Content Organization

Documentation content is organized by language using a directory structure that mirrors the navigation hierarchy for each locale. While the physical directory structure is not shown in the provided files, the content organization is managed through the routing and page map system.

### Language-Specific Page Maps

The `LanguageLayout` component fetches language-specific navigation structure using the `getPageMap` function [website/app/[lang]/layout.tsx:21]():

```typescript
let sourcePageMap = await getPageMap(`/${lang}`);
```

This function returns a page map object containing:
- Navigation structure for the current language
- Page metadata (titles, descriptions)
- Routing information for all documentation pages
- Sidebar hierarchy

The page map is then passed to the Nextra `Layout` component [website/app/[lang]/layout.tsx:81]():

```typescript
<Layout
  pageMap={sourcePageMap}
  i18n={[
    { locale: "en", name: "English" },
    { locale: "zh", name: "中文" },
    { locale: "de", name: "Deutsch" },
    { locale: "fr", name: "Français" },
    { locale: "ru", name: "Русский" },
    { locale: "ja", name: "日本語" },
  ]}
>
```

### Content Directory Structure

Based on the configuration [website/next.config.mjs:8](), the content directory base path is set to root:

```javascript
contentDirBasePath: "/"
```

This means MDX files are organized as:
- `/content/en/**/*.md` - English content
- `/content/zh/**/*.md` - Chinese content
- `/content/de/**/*.md` - German content
- `/content/fr/**/*.md` - French content
- `/content/ru/**/*.md` - Russian content
- `/content/ja/**/*.md` - Japanese content

Each language directory contains:
- `index.md` - Language-specific homepage
- Subdirectories for documentation sections (cli, core, tools, examples)
- `_meta.ts` files defining navigation structure for each section

**Diagram: Content Organization and Resolution**

```mermaid
graph TB
    URLParam["URL Parameter<br/>lang = 'zh'"]
    GetPageMap["getPageMap('zh')<br/>nextra/page-map"]
    ContentDir["Content Directory<br/>/content/zh/"]
    MetaFiles["Navigation Metadata<br/>zh/_meta.ts files"]
    PageMap["Page Map Object<br/>Navigation structure"]
    
    MDXPath["mdxPath parameter<br/>['cli', 'configuration']"]
    ImportPage["importPage(mdxPath, lang)<br/>nextra/pages"]
    ResolvePath["Resolve to file path<br/>/content/zh/cli/configuration.md"]
    LoadMDX["Load and parse MDX file"]
    ExtractData["Extract metadata, toc, content"]
    
    URLParam --> GetPageMap
    GetPageMap --> ContentDir
    ContentDir --> MetaFiles
    MetaFiles --> PageMap
    
    MDXPath --> ImportPage
    URLParam --> ImportPage
    ImportPage --> ResolvePath
    ResolvePath --> LoadMDX
    LoadMDX --> ExtractData
```

**Sources:** [website/app/[lang]/layout.tsx:17-86](), [website/next.config.mjs:8]()

---

## Static Site Generation

The multi-language system pre-generates all pages at build time using Next.js's static site generation capabilities. This produces a fully static site with zero server-side rendering.

### generateStaticParams Function

The [website/app/[lang]/[[...mdxPath]]/page.jsx:5-15]() exports a `generateStaticParams` function that generates all possible route combinations:

```javascript
export const generateStaticParams = async () => {
  const originalGenerateParams = generateStaticParamsFor("mdxPath");
  const params = await originalGenerateParams();
  // Filter out image file paths
  return params.filter((param) => {
    const path = Array.isArray(param.mdxPath)
      ? param.mdxPath.join("/")
      : param.mdxPath || "";
    return !path.match(/\.(png|jpg|jpeg|gif|svg|ico|webp)$/i);
  });
};
```

This function:
1. Calls Nextra's `generateStaticParamsFor("mdxPath")` to enumerate all MDX files across all languages
2. Filters out image files to prevent them from being treated as pages
3. Returns an array of `{ lang, mdxPath }` objects for each page to be generated

The result is that Next.js generates a static HTML file for every documentation page in every language during the build process.

### Metadata Generation

The [website/app/[lang]/[[...mdxPath]]/page.jsx:18-22]() also exports a `generateMetadata` function for SEO:

```javascript
export async function generateMetadata(props) {
  const params = await props.params;
  const { metadata } = await importPage(params.mdxPath, params.lang);
  return metadata;
}
```

This extracts metadata (title, description, Open Graph tags) from the MDX frontmatter for each page, ensuring proper SEO for all language variants.

### Build Configuration

The static export is configured in [website/next.config.mjs:26-27]():

```javascript
output: "export",
trailingSlash: true,
```

This tells Next.js to:
- Generate a fully static site with no server-side rendering
- Add trailing slashes to all URLs for compatibility with static hosting

**Diagram: Static Generation Process**

```mermaid
graph LR
    BuildStart["npm run build"]
    GenerateParams["generateStaticParams()<br/>enumerate all pages"]
    
    subgraph "For each (lang, mdxPath)"
        ImportPage["importPage(mdxPath, lang)"]
        GenerateMeta["generateMetadata(props)"]
        RenderPage["Render React component tree"]
        OutputHTML["Output static HTML file"]
    end
    
    Pagefind["pagefind CLI<br/>Generate search index"]
    Deploy["Deploy to GitHub Pages"]
    
    BuildStart --> GenerateParams
    GenerateParams --> ImportPage
    ImportPage --> GenerateMeta
    GenerateMeta --> RenderPage
    RenderPage --> OutputHTML
    OutputHTML --> Pagefind
    Pagefind --> Deploy
```

**Sources:** [website/app/[lang]/[[...mdxPath]]/page.jsx:5-22](), [website/next.config.mjs:26-27]()

---

## Page Rendering Pipeline

The page rendering pipeline handles the transformation of MDX source files into rendered HTML pages with proper localization context.

### importPage Function

The core of the rendering pipeline is the `importPage` function from Nextra [website/app/[lang]/[[...mdxPath]]/page.jsx:29]():

```javascript
const result = await importPage(params.mdxPath, params.lang);
const { default: MDXContent, toc, metadata, sourceCode } = result;
```

This function:
1. Takes the `mdxPath` array (e.g., `['cli', 'configuration']`) and `lang` (e.g., `'zh'`)
2. Resolves the file path to the corresponding MDX file (e.g., `/content/zh/cli/configuration.md`)
3. Loads and compiles the MDX content
4. Extracts the frontmatter metadata
5. Generates the table of contents (TOC) from headings
6. Returns an object with:
   - `default`: The React component for the MDX content
   - `toc`: Array of heading objects for the table of contents
   - `metadata`: Page metadata from frontmatter
   - `sourceCode`: Raw MDX source code

### Wrapper Component Integration

The rendered MDX content is wrapped in a `Wrapper` component [website/app/[lang]/[[...mdxPath]]/page.jsx:25-36]():

```javascript
const Wrapper = getMDXComponents().wrapper;

const Page = async (props) => {
  const params = await props.params;
  const result = await importPage(params.mdxPath, params.lang);
  const { default: MDXContent, toc, metadata, sourceCode } = result;

  return (
    <Wrapper toc={toc} metadata={metadata} sourceCode={sourceCode}>
      <MDXContent {...props} params={params} />
    </Wrapper>
  );
};
```

The `Wrapper` component (defined in `mdx-components.tsx`, not shown in provided files) provides:
- Context for TOC rendering
- Metadata context for page title and description
- Source code context for "Edit this page" links
- MDX component overrides (images, code blocks, etc.)

**Diagram: Page Rendering Data Flow**

```mermaid
graph TD
    Props["Page props<br/>{params: {lang, mdxPath}}"]
    ImportPage["importPage(mdxPath, lang)<br/>nextra/pages"]
    
    subgraph "importPage Returns"
        MDXContent["MDXContent<br/>React component"]
        TOC["toc<br/>Table of contents array"]
        Metadata["metadata<br/>Frontmatter data"]
        SourceCode["sourceCode<br/>Raw MDX string"]
    end
    
    GetMDXComponents["getMDXComponents()<br/>mdx-components.tsx"]
    Wrapper["Wrapper component<br/>Layout + context provider"]
    Render["Final rendered page<br/>with navigation and content"]
    
    Props --> ImportPage
    ImportPage --> MDXContent
    ImportPage --> TOC
    ImportPage --> Metadata
    ImportPage --> SourceCode
    
    GetMDXComponents --> Wrapper
    MDXContent --> Wrapper
    TOC --> Wrapper
    Metadata --> Wrapper
    SourceCode --> Wrapper
    Wrapper --> Render
```

**Sources:** [website/app/[lang]/[[...mdxPath]]/page.jsx:1-39]()

---

## Language Layout Integration

The `LanguageLayout` component provides the outer shell for all documentation pages, integrating the Nextra theme with language-specific configuration.

### Layout Component Structure

The [website/app/[lang]/layout.tsx:17-86]() defines the `LanguageLayout` component:

```typescript
const LanguageLayout: FC<LayoutProps> = async ({ children, params }) => {
  const { lang } = await params;
  console.log("Language Layout - lang:", lang);

  let sourcePageMap = await getPageMap(`/${lang}`);
```

The component:
1. Extracts the `lang` parameter from the route
2. Fetches the language-specific page map using `getPageMap`
3. Configures the Nextra `Layout` component with localized settings
4. Renders children (the actual page content) within the layout

### Navbar Configuration

The layout includes a custom navbar [website/app/[lang]/layout.tsx:32-61]() with:
- Logo and branding
- GitHub project link
- `LanguageDropdown` component for language switching

```typescript
const navbar = (
  <Navbar
    logo={
      <>
        <span className='ms-2 select-none font-extrabold flex items-center'>
          <img src='...' alt='Qwen Code' width={32} height={32} />
          <span>Qwen</span>
          <span>Code</span>
        </span>
      </>
    }
    projectLink='https://github.com/QwenLM/qwen-code'
  >
    <LanguageDropdown currentLang={lang} />
  </Navbar>
);
```

### Layout Props Configuration

The Nextra `Layout` component is configured with [website/app/[lang]/layout.tsx:64-86]():

| Prop | Value | Purpose |
|------|-------|---------|
| `navbar` | Custom navbar component | Displays logo, GitHub link, and language selector |
| `footer` | `null` | Hides default footer |
| `docsRepositoryBase` | GitHub repo URL | Enables "Edit this page" links |
| `i18n` | Array of locale objects | Defines available languages with display names |
| `sidebar` | Configuration object | Sets default collapse level and auto-collapse behavior |
| `pageMap` | `sourcePageMap` | Language-specific navigation structure |
| `nextThemes` | `{ defaultTheme: "light" }` | Sets default theme |

**Sources:** [website/app/[lang]/layout.tsx:1-90]()

---

## Language Switching

The language switching system allows users to navigate between different language versions of the same page.

### LanguageDropdown Component

The `LanguageDropdown` component is rendered in the navbar [website/app/[lang]/layout.tsx:59]() and receives the current language:

```typescript
<LanguageDropdown currentLang={lang} />
```

While the component implementation is not shown in the provided files, it:
1. Displays the current language name
2. Shows a dropdown menu with all 6 available languages
3. Generates links to the current page in other languages
4. Uses the Nextra i18n configuration to construct proper URLs

### Available Languages

The complete list of supported languages is defined in [website/app/[lang]/layout.tsx:69-76]():

| Locale Code | Display Name | Language |
|------------|--------------|----------|
| `en` | English | English |
| `zh` | 中文 | Chinese (Simplified) |
| `de` | Deutsch | German |
| `fr` | Français | French |
| `ru` | Русский | Russian |
| `ja` | 日本語 | Japanese |

### Language Link Generation

When a user switches languages, the system:
1. Preserves the current page path (`mdxPath`)
2. Changes only the `lang` segment of the URL
3. Navigates to the equivalent page in the target language

For example, switching from English to Chinese on the CLI configuration page:
- From: `/en/cli/configuration`
- To: `/zh/cli/configuration`

This is enabled by the consistent content structure across all language directories.

**Diagram: Language Switching Flow**

```mermaid
graph LR
    CurrentPage["/en/cli/configuration<br/>Current Page"]
    LanguageDropdown["LanguageDropdown<br/>User clicks 'Chinese'"]
    ExtractPath["Extract mdxPath<br/>['cli', 'configuration']"]
    ConstructURL["Construct new URL<br/>/zh/cli/configuration"]
    Navigate["Navigate to new page"]
    LoadContent["Load Chinese MDX content"]
    RenderPage["Render page in Chinese"]
    
    CurrentPage --> LanguageDropdown
    LanguageDropdown --> ExtractPath
    ExtractPath --> ConstructURL
    ConstructURL --> Navigate
    Navigate --> LoadContent
    LoadContent --> RenderPage
```

**Sources:** [website/app/[lang]/layout.tsx:59](), [website/app/[lang]/layout.tsx:69-76]()

---

## Asset Prefix Configuration

The multi-language system integrates with the asset prefix configuration for GitHub Pages deployment.

### Environment-Aware Asset Prefix

The [website/next.config.mjs:12-18]() configures different asset prefixes for development and production:

```javascript
const isProduction = process.env.NODE_ENV === "production";
const assetPrefix = isProduction ? "/qwen-code-docs" : "";

export default withNextra({
  reactStrictMode: true,
  basePath: assetPrefix,
  assetPrefix: assetPrefix,
  // ...
});
```

This ensures:
- In development: Assets are served from root (`/`)
- In production: Assets are prefixed with `/qwen-code-docs` for GitHub Pages

### Language URL Integration

The language routing system automatically respects the configured `basePath`, so production URLs become:
- `https://qwenlm.github.io/qwen-code-docs/en/`
- `https://qwenlm.github.io/qwen-code-docs/zh/cli/configuration/`

The `unstable_shouldAddLocaleToLinks` option [website/next.config.mjs:9]() ensures that all internal links generated by Nextra include both the base path and the language prefix.

**Sources:** [website/next.config.mjs:1-31]()

---

## Summary Table: Multi-Language System Components

| Component | File Path | Role |
|-----------|-----------|------|
| **Middleware** | `website/middleware.ts` | Handles locale detection and routing |
| **Language Layout** | `website/app/[lang]/layout.tsx` | Provides language-specific page shell |
| **Dynamic Page** | `website/app/[lang]/[[...mdxPath]]/page.jsx` | Renders MDX content for specific language |
| **Static Params Generator** | `generateStaticParams` in page.jsx | Enumerates all pages for build |
| **Metadata Generator** | `generateMetadata` in page.jsx | Extracts SEO metadata per language |
| **Content Loader** | `importPage` from nextra/pages | Loads and parses MDX files |
| **Navigation Loader** | `getPageMap` from nextra/page-map | Fetches language-specific navigation |
| **Language Dropdown** | `src/components/language-dropdown` | Enables language switching |
| **I18n Config** | `next.config.mjs` i18n section | Defines supported locales |

This multi-language architecture enables the Qwen Code documentation to serve 6 languages from a single codebase, with full static site generation, proper SEO, and seamless language switching.

---

# Page: Language Routing and Detection

# Language Routing and Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [translator/nextra-template/next.config.mjs](translator/nextra-template/next.config.mjs)
- [website/app/[lang]/[[...mdxPath]]/index.css](website/app/[lang]/[[...mdxPath]]/index.css)
- [website/app/[lang]/[[...mdxPath]]/page.jsx](website/app/[lang]/[[...mdxPath]]/page.jsx)
- [website/app/[lang]/layout.tsx](website/app/[lang]/layout.tsx)
- [website/next.config.mjs](website/next.config.mjs)

</details>



## Purpose and Scope

This document details the language routing and detection system that enables the Qwen Code documentation website to serve content in 6 languages (English, Chinese, German, French, Russian, and Japanese). It covers the URL structure with the `[lang]` parameter, the i18n configuration in Next.js, how language parameters are extracted and propagated through the component hierarchy, and how the system generates static routes for each language.

For information about how MDX content is actually rendered once the language is determined, see [MDX Content Rendering](#4.2). For details on the overall multi-language content organization, see [Multi-Language Content System](#4).

---

## URL Structure and Dynamic Routing Pattern

The documentation website uses Next.js's App Router with a dynamic segment pattern to handle multi-language routing. The route structure is organized as:

```
/[lang]/[[...mdxPath]]
```

This pattern consists of two dynamic segments:
- `[lang]` - A required dynamic segment that captures the language code
- `[[...mdxPath]]` - An optional catch-all segment that captures the documentation path

### Supported Languages

The system supports 6 languages, configured in [website/next.config.mjs:19-22]():

| Locale Code | Language Name | Display Name |
|-------------|---------------|--------------|
| `en` | English | English |
| `zh` | Chinese | 中文 |
| `de` | German | Deutsch |
| `fr` | French | Français |
| `ru` | Russian | Русский |
| `ja` | Japanese | 日本語 |

The `en` locale is configured as the `defaultLocale` in [website/next.config.mjs:21]().

### URL Examples

The routing pattern produces URLs following these structures:

```
/en/                          # English homepage
/zh/cli/commands/             # Chinese CLI commands page
/de/tools/file-system/        # German file system tool page
/fr/core/tools-api/           # French core tools API page
```

**Routing Flow Diagram**

```mermaid
graph TD
    URL["Browser Request<br/>/zh/cli/commands/"]
    NextRouter["Next.js App Router<br/>app/[lang]/[[...mdxPath]]/"]
    LangExtract["Extract lang Parameter<br/>lang = 'zh'"]
    PathExtract["Extract mdxPath Parameter<br/>mdxPath = ['cli', 'commands']"]
    LangLayout["LanguageLayout Component<br/>app/[lang]/layout.tsx"]
    PageComponent["Page Component<br/>app/[lang]/[[...mdxPath]]/page.jsx"]
    GetPageMap["getPageMap(lang)<br/>Load navigation for 'zh'"]
    ImportPage["importPage(mdxPath, lang)<br/>Load content for 'zh/cli/commands'"]
    
    URL --> NextRouter
    NextRouter --> LangExtract
    NextRouter --> PathExtract
    LangExtract --> LangLayout
    PathExtract --> PageComponent
    LangLayout --> GetPageMap
    PageComponent --> ImportPage
```

**Sources:** [website/app/[lang]/layout.tsx:10-19](), [website/app/[lang]/[[...mdxPath]]/page.jsx:1-40](), [website/next.config.mjs:19-22]()

---

## Next.js i18n Configuration

The internationalization system is configured through the `next.config.mjs` file using Next.js's built-in i18n support. The configuration specifies the supported locales and sets the default locale.

### Configuration Structure

The i18n configuration in [website/next.config.mjs:19-22]() defines:

```javascript
i18n: {
  locales: ["en", "zh", "de", "fr", "ru", "ja"],
  defaultLocale: "en",
}
```

### Nextra-Specific Settings

The configuration also includes Nextra-specific routing behavior through [website/next.config.mjs:9]():

```javascript
unstable_shouldAddLocaleToLinks: true
```

This flag instructs Nextra to automatically prefix internal links with the current locale, ensuring that navigation remains within the same language context.

### Asset Prefix and Base Path

For GitHub Pages deployment, the configuration sets environment-aware asset prefixing in [website/next.config.mjs:12-18]():

| Environment | assetPrefix | basePath |
|-------------|-------------|----------|
| Production | `/qwen-code-docs` | `/qwen-code-docs` |
| Development | `""` (empty) | `""` (empty) |

This ensures that all assets and routes are correctly prefixed with the repository name in production while maintaining clean URLs in development.

**i18n Configuration Flow**

```mermaid
graph LR
    NextConfig["next.config.mjs"]
    I18nConfig["i18n Configuration<br/>locales + defaultLocale"]
    NextraConfig["Nextra Configuration<br/>unstable_shouldAddLocaleToLinks"]
    BuildProcess["Next.js Build Process"]
    StaticGen["Static Route Generation"]
    Routes["Generated Routes:<br/>/en/, /zh/, /de/, /fr/, /ru/, /ja/"]
    
    NextConfig --> I18nConfig
    NextConfig --> NextraConfig
    I18nConfig --> BuildProcess
    NextraConfig --> BuildProcess
    BuildProcess --> StaticGen
    StaticGen --> Routes
```

**Sources:** [website/next.config.mjs:1-31](), [translator/nextra-template/next.config.mjs:1-38]()

---

## Language Parameter Extraction and Propagation

The language parameter flows through the component hierarchy from the URL to individual components that need language context.

### Layout-Level Language Extraction

The `LanguageLayout` component receives the language parameter through Next.js's params prop. In [website/app/[lang]/layout.tsx:17-19](), the component is defined as:

```typescript
const LanguageLayout: FC<LayoutProps> = async ({ children, params }) => {
  const { lang } = await params;
  console.log("Language Layout - lang:", lang);
```

The `params` prop is a Promise that resolves to an object containing the `lang` parameter extracted from the URL segment. The component awaits this promise to access the language code.

### Page-Level Language Extraction

Similarly, the page component extracts both the language and path parameters. In [website/app/[lang]/[[...mdxPath]]/page.jsx:27-29](), the extraction occurs:

```javascript
const Page = async (props) => {
  const params = await props.params;
  const result = await importPage(params.mdxPath, params.lang);
```

The `params` object contains:
- `params.lang` - The language code from the `[lang]` segment
- `params.mdxPath` - The document path from the `[[...mdxPath]]` catch-all segment

### Language Propagation to Nextra Functions

Once extracted, the language parameter is passed to Nextra's core functions:

1. **getPageMap** - In [website/app/[lang]/layout.tsx:21](), the language is used to fetch language-specific navigation:
   ```typescript
   let sourcePageMap = await getPageMap(`/${lang}`);
   ```

2. **importPage** - In [website/app/[lang]/[[...mdxPath]]/page.jsx:29](), the language determines which MDX content to load:
   ```javascript
   const result = await importPage(params.mdxPath, params.lang);
   ```

**Language Parameter Flow Diagram**

```mermaid
graph TD
    URL["URL: /zh/cli/commands/"]
    NextJSRouter["Next.js Router"]
    ParamsPromise["params Promise<br/>{lang: 'zh', mdxPath: ['cli', 'commands']}"]
    LayoutAwait["await params in LanguageLayout"]
    PageAwait["await props.params in Page"]
    LangVar["lang variable = 'zh'"]
    
    GetPageMapCall["getPageMap('/{lang}')<br/>with lang='zh'"]
    ImportPageCall["importPage(mdxPath, lang)<br/>with lang='zh'"]
    
    NavStructure["Navigation Structure<br/>zh/_meta.ts"]
    MDXContent["MDX Content<br/>zh/cli/commands.md"]
    
    URL --> NextJSRouter
    NextJSRouter --> ParamsPromise
    ParamsPromise --> LayoutAwait
    ParamsPromise --> PageAwait
    
    LayoutAwait --> LangVar
    PageAwait --> LangVar
    
    LangVar --> GetPageMapCall
    LangVar --> ImportPageCall
    
    GetPageMapCall --> NavStructure
    ImportPageCall --> MDXContent
```

**Sources:** [website/app/[lang]/layout.tsx:17-21](), [website/app/[lang]/[[...mdxPath]]/page.jsx:27-30]()

---

## Layout Component Language Integration

The `LanguageLayout` component integrates the detected language into the Nextra theme system through several mechanisms.

### Language-Aware Navigation

The component passes the language parameter to the `LanguageDropdown` component in [website/app/[lang]/layout.tsx:59]():

```typescript
<LanguageDropdown currentLang={lang} />
```

This enables the dropdown to display the current language and provide switching functionality to other languages.

### i18n Configuration in Layout

The Nextra `Layout` component receives i18n configuration in [website/app/[lang]/layout.tsx:69-76]():

```typescript
i18n={[
  { locale: "en", name: "English" },
  { locale: "zh", name: "中文" },
  { locale: "de", name: "Deutsch" },
  { locale: "fr", name: "Français" },
  { locale: "ru", name: "Русский" },
  { locale: "ja", name: "日本語" },
]}
```

This array defines the available locales and their display names, enabling Nextra's internal language switching functionality.

### Language-Specific Page Map

The `pageMap` prop receives the language-specific navigation structure in [website/app/[lang]/layout.tsx:81]():

```typescript
pageMap={sourcePageMap}
```

This `sourcePageMap` was previously fetched using the language parameter, ensuring that the sidebar navigation displays the correct structure for the current language.

**LanguageLayout Integration Diagram**

```mermaid
graph TD
    LangParam["lang Parameter<br/>from URL"]
    LanguageLayout["LanguageLayout Component"]
    
    GetPageMapFunc["getPageMap('/{lang}')<br/>Line 21"]
    SourcePageMap["sourcePageMap Variable<br/>Language-specific navigation"]
    
    NavbarComponent["Navbar Component<br/>Lines 32-61"]
    LangDropdown["LanguageDropdown Component<br/>currentLang={lang}"]
    
    LayoutComponent["Nextra Layout Component<br/>Lines 64-86"]
    I18nProp["i18n Prop<br/>Array of locale configs"]
    PageMapProp["pageMap Prop<br/>sourcePageMap"]
    
    LangParam --> GetPageMapFunc
    GetPageMapFunc --> SourcePageMap
    
    LangParam --> LangDropdown
    LangDropdown --> NavbarComponent
    NavbarComponent --> LayoutComponent
    
    SourcePageMap --> PageMapProp
    PageMapProp --> LayoutComponent
    
    I18nProp --> LayoutComponent
```

**Sources:** [website/app/[lang]/layout.tsx:17-86]()

---

## Static Route Generation for All Languages

During the build process, Next.js generates static routes for all combinations of languages and content paths. This is handled by the `generateStaticParams` function.

### generateStaticParams Implementation

The function in [website/app/[lang]/[[...mdxPath]]/page.jsx:5-15]() generates all possible route combinations:

```javascript
export const generateStaticParams = async () => {
  const originalGenerateParams = generateStaticParamsFor("mdxPath");
  const params = await originalGenerateParams();
  // Filter out image file paths
  return params.filter((param) => {
    const path = Array.isArray(param.mdxPath)
      ? param.mdxPath.join("/")
      : param.mdxPath || "";
    return !path.match(/\.(png|jpg|jpeg|gif|svg|ico|webp)$/i);
  });
};
```

This function:
1. Calls Nextra's `generateStaticParamsFor` to generate path parameters
2. Filters out image file paths to prevent them from being treated as pages
3. Returns an array of parameter objects containing `lang` and `mdxPath` combinations

### Generated Parameter Structure

The function produces parameter objects with this structure:

```javascript
[
  { lang: "en", mdxPath: [] },                    // /en/
  { lang: "en", mdxPath: ["cli", "commands"] },   // /en/cli/commands/
  { lang: "zh", mdxPath: [] },                    // /zh/
  { lang: "zh", mdxPath: ["cli", "commands"] },   // /zh/cli/commands/
  // ... and so on for all 6 languages
]
```

### Metadata Generation

The `generateMetadata` function in [website/app/[lang]/[[...mdxPath]]/page.jsx:18-22]() generates SEO metadata for each language/path combination:

```javascript
export async function generateMetadata(props) {
  const params = await props.params;
  const { metadata } = await importPage(params.mdxPath, params.lang);
  return metadata;
}
```

This ensures that each page has language-appropriate metadata including title, description, and Open Graph tags.

**Static Generation Process**

```mermaid
graph TD
    BuildStart["Next.js Build<br/>npm run build"]
    GenStaticParams["generateStaticParams()<br/>Called for all route patterns"]
    
    GenerateFor["generateStaticParamsFor('mdxPath')<br/>Nextra function"]
    AllParams["All Parameter Combinations<br/>{lang, mdxPath} objects"]
    FilterImages["Filter Image Paths<br/>Exclude .png, .jpg, etc."]
    
    FinalParams["Final Parameter Array<br/>6 languages × N pages"]
    
    GenMetadata["generateMetadata(params)<br/>For each param set"]
    ImportPageMeta["importPage(mdxPath, lang)<br/>Extract metadata"]
    
    RenderPage["Render Page Component<br/>For each param set"]
    StaticHTML["Static HTML Files<br/>out/en/, out/zh/, etc."]
    
    BuildStart --> GenStaticParams
    GenStaticParams --> GenerateFor
    GenerateFor --> AllParams
    AllParams --> FilterImages
    FilterImages --> FinalParams
    
    FinalParams --> GenMetadata
    GenMetadata --> ImportPageMeta
    
    FinalParams --> RenderPage
    RenderPage --> StaticHTML
```

**Sources:** [website/app/[lang]/[[...mdxPath]]/page.jsx:5-22]()

---

## Language Detection Summary

The language routing and detection system operates through a coordinated flow:

| Stage | Component/Function | Responsibility |
|-------|-------------------|----------------|
| **URL Parsing** | Next.js Router | Extracts `[lang]` segment from URL |
| **Configuration** | `next.config.mjs` | Defines supported locales and default |
| **Layout Level** | `LanguageLayout` | Receives lang param, fetches language-specific pageMap |
| **Page Level** | Page component | Receives lang param, loads language-specific content |
| **Navigation** | `LanguageDropdown` | Displays current language, enables switching |
| **Build Time** | `generateStaticParams` | Generates all language/path combinations |
| **SEO** | `generateMetadata` | Creates language-specific metadata |

### Key Code Entities

The following code entities are central to language routing:

- **`[lang]`** - Dynamic route segment capturing language code
- **`params.lang`** - Extracted language parameter in components
- **`getPageMap(\`/${lang}\`)`** - Fetches language-specific navigation in [website/app/[lang]/layout.tsx:21]()
- **`importPage(params.mdxPath, params.lang)`** - Loads language-specific content in [website/app/[lang]/[[...mdxPath]]/page.jsx:29]()
- **`generateStaticParamsFor("mdxPath")`** - Generates route combinations in [website/app/[lang]/[[...mdxPath]]/page.jsx:6]()
- **`i18n.locales`** - Array of supported language codes in [website/next.config.mjs:20]()
- **`i18n.defaultLocale`** - Default language configuration in [website/next.config.mjs:21]()

**Sources:** [website/app/[lang]/layout.tsx:1-90](), [website/app/[lang]/[[...mdxPath]]/page.jsx:1-40](), [website/next.config.mjs:1-31]()

---

# Page: MDX Content Rendering

# MDX Content Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/app/[lang]/[[...mdxPath]]/index.css](website/app/[lang]/[[...mdxPath]]/index.css)
- [website/app/[lang]/[[...mdxPath]]/page.jsx](website/app/[lang]/[[...mdxPath]]/page.jsx)
- [website/app/[lang]/layout.tsx](website/app/[lang]/layout.tsx)
- [website/mdx-components.tsx](website/mdx-components.tsx)

</details>



This document explains how MDX documentation files are processed and rendered into HTML pages. It covers the static generation process, metadata extraction, table of contents (TOC) generation, custom MDX component registration, and the Wrapper component that provides layout context. For information about language routing and detection, see [Language Routing and Detection](#4.1). For details about the component library used in layouts, see [Component Library](#5).

## Overview

The MDX content rendering system transforms Markdown files with JSX (MDX) into fully-rendered documentation pages. The pipeline involves three main stages: static parameter generation for build-time pre-rendering, dynamic page import with metadata extraction, and component-wrapped rendering with custom MDX components.

**MDX Content Rendering Pipeline**

```mermaid
graph TD
    BuildTime["Build Time"]
    RequestTime["Request Time"]
    
    GenParams["generateStaticParams()<br/>Filter and enumerate routes"]
    GenMeta["generateMetadata()<br/>Extract SEO metadata"]
    
    PageRequest["Page Request<br/>/[lang]/[[...mdxPath]]"]
    ImportFn["importPage(mdxPath, lang)<br/>nextra/pages"]
    
    ParsedContent["Parsed Result"]
    MDXDefault["default: MDXContent<br/>React component"]
    TOC["toc: Table of Contents<br/>Heading structure"]
    Metadata["metadata: Page Metadata<br/>Title, description"]
    SourceCode["sourceCode: Raw Content"]
    
    WrapperComp["Wrapper Component<br/>from useMDXComponents()"]
    CustomComponents["Custom MDX Components<br/>img → CustomImg"]
    
    FinalRender["Final Rendered Page<br/>HTML output"]
    
    BuildTime --> GenParams
    BuildTime --> GenMeta
    
    RequestTime --> PageRequest
    PageRequest --> ImportFn
    
    ImportFn --> ParsedContent
    ParsedContent --> MDXDefault
    ParsedContent --> TOC
    ParsedContent --> Metadata
    ParsedContent --> SourceCode
    
    MDXDefault --> WrapperComp
    TOC --> WrapperComp
    Metadata --> WrapperComp
    SourceCode --> WrapperComp
    
    CustomComponents --> MDXDefault
    
    WrapperComp --> FinalRender
```

Sources: [website/app/[lang]/[[...mdxPath]]/page.jsx:1-39]()

## Static Generation Process

The page component uses Next.js App Router's static generation API to pre-render all documentation pages at build time. This involves two primary functions: `generateStaticParams()` for enumerating routes and `generateMetadata()` for SEO optimization.

### Route Enumeration with generateStaticParams

The `generateStaticParams()` function generates all possible route combinations for the `[[...mdxPath]]` catch-all route segment. It delegates to Nextra's `generateStaticParamsFor()` utility and filters out non-documentation paths.

| Function | Source | Purpose |
|----------|--------|---------|
| `generateStaticParams` | [website/app/[lang]/[[...mdxPath]]/page.jsx:5-15]() | Enumerate all valid documentation routes |
| `generateStaticParamsFor` | nextra/pages | Core Nextra utility for route generation |

The filtering logic removes image file paths that may appear in the file system but should not be rendered as pages:

```javascript
return params.filter((param) => {
  const path = Array.isArray(param.mdxPath)
    ? param.mdxPath.join("/")
    : param.mdxPath || "";
  return !path.match(/\.(png|jpg|jpeg|gif|svg|ico|webp)$/i);
});
```

This regex pattern excludes common image extensions, ensuring only valid MDX files are processed.

Sources: [website/app/[lang]/[[...mdxPath]]/page.jsx:5-15]()

### Metadata Extraction with generateMetadata

The `generateMetadata()` function extracts SEO-related metadata from each page during the build process. It uses the same `importPage()` function that will be used at render time, but only accesses the `metadata` property.

```javascript
export async function generateMetadata(props) {
  const params = await props.params;
  const { metadata } = await importPage(params.mdxPath, params.lang);
  return metadata;
}
```

The metadata typically includes:
- Page title
- Description for search engine snippets
- OpenGraph tags for social media sharing
- Language-specific canonical URLs

Sources: [website/app/[lang]/[[...mdxPath]]/page.jsx:18-22]()

## Page Import and Content Extraction

The core of MDX rendering is the `importPage()` function from `nextra/pages`, which loads and parses MDX files into structured data.

**importPage Function Flow**

```mermaid
graph LR
    Input["Input Parameters"]
    MdxPath["mdxPath: string[]<br/>e.g., ['cli', 'commands']"]
    Lang["lang: string<br/>e.g., 'en'"]
    
    ImportFn["importPage(mdxPath, lang)"]
    
    FileSystem["File System"]
    MDXFile["content/en/cli/commands.md"]
    
    Parser["MDX Parser"]
    
    Output["Return Object"]
    DefaultComp["default: React.FC<br/>Rendered MDX"]
    TOCData["toc: Heading[]<br/>Parsed headings"]
    MetaData["metadata: Metadata<br/>Title, description"]
    SourceData["sourceCode: string<br/>Raw markdown"]
    
    Input --> MdxPath
    Input --> Lang
    
    MdxPath --> ImportFn
    Lang --> ImportFn
    
    ImportFn --> FileSystem
    FileSystem --> MDXFile
    
    MDXFile --> Parser
    
    Parser --> Output
    Output --> DefaultComp
    Output --> TOCData
    Output --> MetaData
    Output --> SourceData
```

Sources: [website/app/[lang]/[[...mdxPath]]/page.jsx:29-30]()

### Content Structure

The result from `importPage()` contains four key properties:

| Property | Type | Description |
|----------|------|-------------|
| `default` | `React.FC` | The compiled MDX component ready to render |
| `toc` | `Array<Heading>` | Table of contents with heading hierarchy |
| `metadata` | `Metadata` | Page title, description, and other frontmatter |
| `sourceCode` | `string` | Original markdown source for edit links |

The table of contents (`toc`) is automatically generated from markdown headings (h1-h6), enabling Nextra to render a navigation sidebar showing document structure.

Sources: [website/app/[lang]/[[...mdxPath]]/page.jsx:30]()

## MDX Component Customization

The `useMDXComponents` function in `mdx-components.tsx` registers custom React components that replace default HTML elements in rendered MDX. This allows environment-aware behavior and enhanced functionality.

**MDX Component Registration Flow**

```mermaid
graph TD
    NextraDocs["nextra-theme-docs"]
    GetDocsMDX["getDocsMDXComponents()"]
    
    DocsComponents["Base Docs Components"]
    PreComp["Pre component<br/>Code blocks"]
    WithIcons["withIcons() wrapper"]
    GitHubIcon["GitHubIcon for JS"]
    
    CustomImg["CustomImg Component<br/>Environment-aware paths"]
    
    UseMDX["useMDXComponents(components)"]
    
    Merge["Component Merging"]
    FinalComponents["Final Component Map"]
    
    MDXRender["MDX Renderer"]
    HTMLOutput["HTML Output"]
    
    NextraDocs --> GetDocsMDX
    GetDocsMDX --> DocsComponents
    DocsComponents --> PreComp
    PreComp --> WithIcons
    WithIcons --> GitHubIcon
    
    DocsComponents --> Merge
    CustomImg --> Merge
    
    Merge --> UseMDX
    UseMDX --> FinalComponents
    
    FinalComponents --> MDXRender
    MDXRender --> HTMLOutput
```

Sources: [website/mdx-components.tsx:1-28]()

### CustomImg Component

The `CustomImg` component replaces the standard `<img>` element to handle environment-specific asset paths. This is necessary because GitHub Pages deployments require a base path prefix.

```typescript
const CustomImg = (props: ImgHTMLAttributes<HTMLImageElement>) => {
  const { src, ...rest } = props;
  const isProduction = process.env.NODE_ENV === "production";
  const assetPrefix = isProduction ? "/qwen-code-docs" : "";
  const adjustedSrc = src?.replace(/\.\.\/assets\//, `${assetPrefix}/assets/`);
  return <img src={adjustedSrc} {...rest} />;
};
```

| Environment | Asset Prefix | Example Transformation |
|-------------|--------------|------------------------|
| Development | `` (empty) | `../assets/logo.png` → `/assets/logo.png` |
| Production | `/qwen-code-docs` | `../assets/logo.png` → `/qwen-code-docs/assets/logo.png` |

This ensures images referenced in MDX files with relative paths (`../assets/image.png`) resolve correctly in both local development and deployed environments.

Sources: [website/mdx-components.tsx:9-17]()

### Component Override Pattern

The `useMDXComponents` function follows a merge pattern:

1. Import base components from `nextra-theme-docs` via `getDocsMDXComponents()`
2. Enhance the `pre` component with icon support using `withIcons()`
3. Override the `img` component with `CustomImg`
4. Merge with any additional components passed as arguments

```typescript
export const useMDXComponents: UseMDXComponents<any> = (components = {}) => ({
  ...docsComponents,
  img: CustomImg,
  ...components,
});
```

This pattern allows selective customization while preserving all default Nextra theme behaviors.

Sources: [website/mdx-components.tsx:19-27]()

## Content Rendering with Wrapper Component

The final rendering step wraps the parsed MDX content in a Wrapper component that provides layout context and passes through critical metadata.

### Page Component Structure

The page component at `[lang]/[[...mdxPath]]/page.jsx` orchestrates the rendering:

```javascript
const Wrapper = getMDXComponents().wrapper;

const Page = async (props) => {
  const params = await props.params;
  const result = await importPage(params.mdxPath, params.lang);
  const { default: MDXContent, toc, metadata, sourceCode } = result;

  return (
    <Wrapper toc={toc} metadata={metadata} sourceCode={sourceCode}>
      <MDXContent {...props} params={params} />
    </Wrapper>
  );
};
```

**Wrapper Component Data Flow**

```mermaid
graph TD
    ImportResult["importPage() Result"]
    
    MDXContent["MDXContent Component<br/>Compiled JSX"]
    TOC["toc: Heading[]<br/>Document structure"]
    Meta["metadata: Metadata<br/>Page info"]
    Source["sourceCode: string<br/>Raw content"]
    
    Wrapper["Wrapper Component<br/>from useMDXComponents()"]
    
    Context["React Context<br/>Available to children"]
    LayoutInfo["Layout information"]
    TOCNav["TOC navigation data"]
    EditLink["Edit link generation"]
    
    RenderedContent["Rendered MDXContent"]
    
    FinalOutput["Complete Page"]
    SidebarTOC["Sidebar TOC"]
    MainContent["Main content area"]
    EditButton["Edit this page link"]
    
    ImportResult --> MDXContent
    ImportResult --> TOC
    ImportResult --> Meta
    ImportResult --> Source
    
    TOC --> Wrapper
    Meta --> Wrapper
    Source --> Wrapper
    MDXContent --> Wrapper
    
    Wrapper --> Context
    Context --> LayoutInfo
    Context --> TOCNav
    Context --> EditLink
    
    Wrapper --> RenderedContent
    
    RenderedContent --> FinalOutput
    TOCNav --> SidebarTOC
    RenderedContent --> MainContent
    EditLink --> EditButton
    
    SidebarTOC --> FinalOutput
    MainContent --> FinalOutput
    EditButton --> FinalOutput
```

Sources: [website/app/[lang]/[[...mdxPath]]/page.jsx:25-36]()

### Wrapper Component Responsibilities

The Wrapper component (provided by Nextra theme) handles:

| Responsibility | Input | Purpose |
|----------------|-------|---------|
| TOC Generation | `toc` prop | Renders right sidebar with heading navigation |
| Metadata Context | `metadata` prop | Provides title, description to layout |
| Edit Link | `sourceCode` prop | Enables "Edit this page" functionality |
| Layout Structure | Children | Wraps content in proper semantic HTML |

The `toc` prop enables the automatic table of contents sidebar that appears on the right side of documentation pages, showing all h2 and h3 headings with anchor links.

Sources: [website/app/[lang]/[[...mdxPath]]/page.jsx:33-35]()

## Asset Path Resolution

Asset paths in MDX files require special handling to work correctly in both development and production environments. The system uses two complementary mechanisms.

### Production Asset Prefix

The `CustomImg` component handles image path transformations at render time:

```typescript
const isProduction = process.env.NODE_ENV === "production";
const assetPrefix = isProduction ? "/qwen-code-docs" : "";
const adjustedSrc = src?.replace(/\.\.\/assets\//, `${assetPrefix}/assets/`);
```

This transformation occurs for every `<img>` tag rendered in MDX content, converting relative paths to absolute paths with the GitHub Pages base path.

### CSS Asset Handling

The index.css file imports Tailwind CSS and Nextra theme styles with proper module resolution:

```css
@import "tailwindcss";
@import "tw-animate-css";
@import "nextra-theme-docs/style.css";
@source "../**/*.{ts,tsx}";
```

The `@source` directive tells Tailwind to scan parent directories for class usage, ensuring all dynamically-used classes are included in the production build.

Sources: [website/app/[lang]/[[...mdxPath]]/index.css:1-4](), [website/mdx-components.tsx:12-16]()

## Integration with Language Routing

The MDX rendering system integrates seamlessly with the language routing system described in [Language Routing and Detection](#4.1). The `page.jsx` component receives the `lang` parameter from the `[lang]` route segment and passes it to `importPage()`, which loads the correct language-specific MDX file.

```javascript
const result = await importPage(params.mdxPath, params.lang);
```

This allows the same rendering pipeline to handle content in all six supported languages (en, zh, de, fr, ru, ja) without any language-specific code paths.

Sources: [website/app/[lang]/[[...mdxPath]]/page.jsx:29]()

---

# Page: Component Library

# Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [translator/nextra-template/app/[lang]/layout.tsx](translator/nextra-template/app/[lang]/layout.tsx)
- [website/app/layout.tsx](website/app/layout.tsx)
- [website/src/components/comparison-section.tsx](website/src/components/comparison-section.tsx)
- [website/src/components/cta-section.tsx](website/src/components/cta-section.tsx)
- [website/src/components/custom-navbar.tsx](website/src/components/custom-navbar.tsx)
- [website/src/components/features-section.tsx](website/src/components/features-section.tsx)
- [website/src/components/font-loader.tsx](website/src/components/font-loader.tsx)
- [website/src/components/hero-section.tsx](website/src/components/hero-section.tsx)
- [website/src/components/installation-section.tsx](website/src/components/installation-section.tsx)
- [website/src/components/language-dropdown.tsx](website/src/components/language-dropdown.tsx)
- [website/src/components/product-highlights.tsx](website/src/components/product-highlights.tsx)
- [website/src/components/usage-examples.tsx](website/src/components/usage-examples.tsx)
- [website/src/styles/globals.css](website/src/styles/globals.css)

</details>



## Purpose and Scope

This document provides an overview of the React component system used in the Qwen Code documentation website. The component library is organized into four main categories: layout components that structure the application, marketing components that compose the landing page, navigation components that handle routing and language selection, and MDX rendering components that customize documentation display.

For detailed information about each category, see:
- Layout components: [Layout Components](#5.1)
- Marketing components: [Marketing Components](#5.2)
- Navigation components: [Navigation Components](#5.3)
- MDX rendering components: [MDX Components](#5.4)

For styling system details, see [Styling and Theming System](#3).

## Component Architecture Overview

The component library is built on Next.js 14 with React and integrates with the Nextra documentation theme. Components are organized by functional responsibility and follow a hierarchical composition pattern.

### Component Hierarchy

```mermaid
graph TB
    RootLayout["RootLayout<br/>(app/layout.tsx)"]
    LanguageLayout["LanguageLayout<br/>([lang]/layout.tsx)"]
    NextraLayout["Layout<br/>(nextra-theme-docs)"]
    
    CustomNavbar["CustomNavbar<br/>(custom-navbar.tsx)"]
    LanguageDropdown["LanguageDropdown<br/>(language-dropdown.tsx)"]
    
    IndexPage["Index Page<br/>(Marketing)"]
    MDXPage["MDX Page<br/>(Documentation)"]
    
    HeroSection["HeroSection<br/>(hero-section.tsx)"]
    FeaturesSection["FeaturesSection<br/>(features-section.tsx)"]
    ComparisonSection["ComparisonSection<br/>(comparison-section.tsx)"]
    InstallationSection["InstallationSection<br/>(installation-section.tsx)"]
    UsageExamples["UsageExamples<br/>(usage-examples.tsx)"]
    CTASection["CTASection<br/>(cta-section.tsx)"]
    
    ProductHighlights["ProductHighlights<br/>(product-highlights.tsx)"]
    
    FontLoader["FontLoader<br/>(font-loader.tsx)"]
    
    RootLayout --> FontLoader
    RootLayout --> LanguageLayout
    LanguageLayout --> CustomNavbar
    CustomNavbar --> LanguageDropdown
    LanguageLayout --> NextraLayout
    NextraLayout --> IndexPage
    NextraLayout --> MDXPage
    
    IndexPage --> HeroSection
    IndexPage --> FeaturesSection
    IndexPage --> ComparisonSection
    IndexPage --> InstallationSection
    InstallationSection --> ProductHighlights
    IndexPage --> UsageExamples
    IndexPage --> CTASection
```

**Sources:** [website/app/layout.tsx:1-57](), [translator/nextra-template/app/[lang]/layout.tsx:1-78](), [website/src/components/hero-section.tsx:1-125](), [website/src/components/features-section.tsx:1-142]()

### Component Categories

The following table summarizes the component categories and their primary responsibilities:

| Category | Components | File Location | Primary Responsibility |
|----------|-----------|---------------|------------------------|
| **Layout** | `RootLayout`, `LanguageLayout` | `app/layout.tsx`, `app/[lang]/layout.tsx` | Application structure, global configuration, language routing |
| **Marketing** | `HeroSection`, `FeaturesSection`, `ComparisonSection`, `InstallationSection`, `UsageExamples`, `CTASection`, `ProductHighlights` | `src/components/*-section.tsx` | Landing page content, feature presentation, call-to-action |
| **Navigation** | `CustomNavbar`, `LanguageDropdown`, `Anchor` | `src/components/custom-navbar.tsx`, `src/components/language-dropdown.tsx` | Site navigation, language switching, GitHub links |
| **Utility** | `FontLoader` | `src/components/font-loader.tsx` | Dynamic font loading with environment-aware paths |
| **MDX** | `CustomImg`, MDX components | Referenced in documentation | Custom MDX rendering for documentation |

**Sources:** [website/src/components/hero-section.tsx:1-125](), [website/src/components/custom-navbar.tsx:1-288](), [website/src/components/font-loader.tsx:1-96]()

## Component File Structure

The component library follows a modular file organization pattern within the `website/src/components/` directory.

### File Location Diagram

```mermaid
graph LR
    subgraph "website/"
        App["app/"]
        Src["src/"]
    end
    
    subgraph "app/ (Next.js App Router)"
        RootLayoutFile["layout.tsx<br/>RootLayout"]
        LangFolder["[lang]/"]
        LangLayoutFile["[lang]/layout.tsx<br/>LanguageLayout"]
    end
    
    subgraph "src/components/"
        NavComp["custom-navbar.tsx<br/>CustomNavbar, Anchor"]
        LangDrop["language-dropdown.tsx<br/>LanguageDropdown"]
        FontComp["font-loader.tsx<br/>FontLoader"]
        HeroComp["hero-section.tsx<br/>HeroSection"]
        FeatComp["features-section.tsx<br/>FeaturesSection"]
        CompComp["comparison-section.tsx<br/>ComparisonSection"]
        InstallComp["installation-section.tsx<br/>InstallationSection"]
        UsageComp["usage-examples.tsx<br/>UsageExamples"]
        CTAComp["cta-section.tsx<br/>CTASection"]
        ProdComp["product-highlights.tsx<br/>ProductHighlights"]
    end
    
    subgraph "src/components/ui/"
        UIComp["button.tsx, card.tsx, badge.tsx<br/>Radix UI Components"]
    end
    
    App --> RootLayoutFile
    App --> LangFolder
    LangFolder --> LangLayoutFile
    Src --> NavComp
    Src --> LangDrop
    Src --> FontComp
    Src --> HeroComp
    Src --> FeatComp
    Src --> CompComp
    Src --> InstallComp
    Src --> UsageComp
    Src --> CTAComp
    Src --> ProdComp
    Src --> UIComp
```

**Sources:** [website/app/layout.tsx:1-57](), [translator/nextra-template/app/[lang]/layout.tsx:1-78](), [website/src/components/custom-navbar.tsx:1-288]()

## Layout Components

Layout components provide the structural foundation for the application. The `RootLayout` component ([website/app/layout.tsx:35-54]()) wraps the entire application and includes:

- HTML element configuration with `suppressHydrationWarning`
- Nextra `Head` component with theme color configuration
- `FontLoader` component for dynamic font injection
- Global metadata configuration

The `LanguageLayout` component ([translator/nextra-template/app/[lang]/layout.tsx:29-67]()) handles language-specific routing and includes:

- Integration with Nextra's `Layout` component
- `CustomNavbar` with `LanguageDropdown`
- Page map retrieval via `getPageMap()`
- Sidebar configuration with collapse settings

**Key Props and Configuration:**

```typescript
// RootLayout metadata
export const metadata: Metadata = {
  description: "x",
  title: { absolute: "", template: "%s | " },
  twitter: { site: "@qwenLLM" },
  appleWebApp: { title: "Qwen Code" }
}

// LanguageLayout page map
const sourcePageMap = await getPageMap(`/${lang}`);
```

For complete details, see [Layout Components](#5.1).

**Sources:** [website/app/layout.tsx:1-57](), [translator/nextra-template/app/[lang]/layout.tsx:1-78]()

## Marketing Components

Marketing components compose the landing page (index page) and present Qwen Code's features, benefits, and installation instructions. These components use a consistent design system with gradient text, purple/violet theming, and Claude Code-inspired aesthetics.

### Marketing Component Data Flow

```mermaid
graph TB
    IndexPage["Index Page<br/>(Root Route)"]
    
    Hero["HeroSection<br/>Line 15-124"]
    Features["FeaturesSection<br/>Line 69-141"]
    Comparison["ComparisonSection<br/>Line 205-399"]
    Installation["InstallationSection<br/>Line 17-142"]
    Usage["UsageExamples<br/>Line 66-132"]
    CTA["CTASection<br/>Line 13-116"]
    
    Highlights["ProductHighlights<br/>Line 3-31"]
    
    UICard["Card<br/>(ui/card.tsx)"]
    UIBadge["Badge<br/>(ui/badge.tsx)"]
    UIButton["Button<br/>(ui/button.tsx)"]
    UITabs["Tabs<br/>(ui/tabs.tsx)"]
    
    IndexPage --> Hero
    IndexPage --> Features
    IndexPage --> Comparison
    IndexPage --> Installation
    Installation --> Highlights
    IndexPage --> Usage
    IndexPage --> CTA
    
    Hero --> UICard
    Hero --> UIBadge
    Hero --> UIButton
    
    Features --> UICard
    Features --> UIBadge
    
    Comparison --> UICard
    Comparison --> UIBadge
    
    Installation --> UICard
    Installation --> UIBadge
    Installation --> UIButton
    Installation --> UITabs
    
    Usage --> UICard
    Usage --> UIBadge
    Usage --> UIButton
    
    CTA --> UIBadge
    CTA --> UIButton
```

### Marketing Component Features

Each marketing component follows a consistent pattern:

| Component | Primary Content | Key Features | Icon Library |
|-----------|----------------|--------------|--------------|
| `HeroSection` | Main value proposition, installation command | Terminal animation, gradient text, trust indicators (14.4k stars) | `Terminal`, `Star`, `GitFork`, `Zap` |
| `FeaturesSection` | Core capabilities (REPL, File ops, SubAgents, AI models) | 4 feature cards + 2 architecture features | `Code2`, `Terminal`, `FileText`, `Database`, `Globe` |
| `ComparisonSection` | Qwen Code vs Claude Code feature matrix | 4 categories with detailed feature comparison, status badges | `Check`, `X`, `Key`, `Terminal`, `Cloud` |
| `InstallationSection` | NPM and source installation tabs | Tabbed interface, copy buttons, ProductHighlights | `Download`, `GitBranch`, `CheckCircle` |
| `UsageExamples` | Real-world usage scenarios | 4 categories: Exploration, Development, Automation, Debugging | `Search`, `Code`, `Workflow`, `Bug` |
| `CTASection` | Call-to-action with feature highlights | Free request stats, GitHub star button, user metrics | `Terminal`, `Github`, `CheckCircle` |
| `ProductHighlights` | Key selling points | Free requests, no credit card, MIT license | `CheckCircle` |

For detailed component specifications, see [Marketing Components](#5.2).

**Sources:** [website/src/components/hero-section.tsx:1-125](), [website/src/components/features-section.tsx:1-142](), [website/src/components/comparison-section.tsx:1-400](), [website/src/components/installation-section.tsx:1-143]()

## Navigation Components

Navigation components handle site-wide navigation, language switching, and external links. The primary navigation is implemented through `CustomNavbar` which replicates Nextra's navbar styling while adding custom functionality.

### Navigation Component Architecture

```mermaid
graph TB
    CustomNavbar["CustomNavbar<br/>(custom-navbar.tsx:100-249)"]
    
    NavbarProps["NavbarProps Interface<br/>Lines 12-22"]
    
    Logo["Logo/Brand<br/>Lines 142-155"]
    ProjectLink["GitHub Link<br/>Lines 226-241"]
    DocumentLink["Documentation Link<br/>Lines 196-223"]
    
    LanguageDropdown["LanguageDropdown<br/>(language-dropdown.tsx:21-137)"]
    
    useGitHubStars["useGitHubStars Hook<br/>Lines 31-70"]
    getUserLanguage["getUserLanguage Function<br/>Lines 73-97"]
    
    Anchor["Anchor Component<br/>Lines 259-287"]
    
    CustomNavbar --> NavbarProps
    CustomNavbar --> Logo
    CustomNavbar --> ProjectLink
    CustomNavbar --> DocumentLink
    CustomNavbar --> LanguageDropdown
    CustomNavbar --> useGitHubStars
    CustomNavbar --> getUserLanguage
    CustomNavbar --> Anchor
    
    useGitHubStars -.->|"Fetches from"| GitHubAPI["GitHub API<br/>api.github.com/repos"]
    getUserLanguage -.->|"Detects from"| URLPath["URL pathname<br/>window.location"]
    
    LanguageDropdown -.->|"Uses"| NextRouter["Next.js useRouter<br/>usePathname"]
```

### CustomNavbar Component

The `CustomNavbar` ([website/src/components/custom-navbar.tsx:100-249]()) provides:

1. **Logo/Brand Display** - Configurable logo with link support
2. **GitHub Repository Link** - With live star count fetching via `useGitHubStars` hook
3. **Documentation Link** - Language-aware routing to documentation
4. **Language Dropdown** - Integrated language selector
5. **Responsive Layout** - Mobile and desktop navigation variants

**Key Props:**

```typescript
interface NavbarProps {
  logo?: React.ReactNode;
  logoLink?: boolean | string;
  projectLink?: string;
  projectIcon?: React.ReactNode;
  chatLink?: string;
  chatIcon?: React.ReactNode;
  className?: string;
  align?: "left" | "right";
  children?: React.ReactNode;
}
```

**GitHub Stars Hook:**

The `useGitHubStars` hook ([website/src/components/custom-navbar.tsx:31-70]()) fetches repository statistics:

```typescript
const { stars, loading } = useGitHubStars(projectLink);
// Fetches from: https://api.github.com/repos/${owner}/${repo}
// Returns: { stars: number | null, loading: boolean }
```

### LanguageDropdown Component

The `LanguageDropdown` ([website/src/components/language-dropdown.tsx:21-137]()) provides language switching functionality:

**Supported Languages:**

| Locale | Name | Flag |
|--------|------|------|
| `en` | English | 🇺🇸 |
| `zh` | 中文 | 🇨🇳 |
| `de` | Deutsch | 🇩🇪 |
| `fr` | Français | 🇫🇷 |
| `ru` | Русский | 🇷🇺 |
| `ja` | 日本語 | 🇯🇵 |

**Language Detection Logic:**

```typescript
// 1. Extract from URL path segments
const pathSegments = pathname.split("/").filter(Boolean);
if (supportedLanguages.includes(pathSegments[0])) {
  return pathSegments[0];
}

// 2. Fallback to browser language
const browserLang = navigator.language.toLowerCase();
if (browserLang.startsWith("zh")) return "zh";
// ... other language checks
return "en"; // default
```

**Language Switching:**

The component modifies the URL path to switch languages ([website/src/components/language-dropdown.tsx:59-79]()):

```typescript
// Replace language code in path
if (languages.some(lang => lang.locale === pathSegments[0])) {
  pathSegments[0] = newLang;
} else {
  pathSegments.unshift(newLang);
}
const newPath = "/" + pathSegments.join("/");
router.push(newPath);
```

For complete navigation component details, see [Navigation Components](#5.3).

**Sources:** [website/src/components/custom-navbar.tsx:1-288](), [website/src/components/language-dropdown.tsx:1-138]()

## Utility Components

### FontLoader Component

The `FontLoader` component ([website/src/components/font-loader.tsx:1-96]()) dynamically injects font definitions into the document head using a client-side `useEffect` hook. This approach enables environment-aware asset path resolution for GitHub Pages deployment.

**Component Implementation:**

```mermaid
graph LR
    FontLoader["FontLoader Component<br/>(useEffect)"]
    
    EnvCheck["Environment Check<br/>process.env.NODE_ENV"]
    PathPrefix["Font Path Prefix<br/>production: /qwen-code-docs<br/>development: ''"]
    
    FontFaces["Font Face Definitions"]
    
    Monoton["Monoton-Regular.ttf<br/>font-weight: normal"]
    OrbitronVar["Orbitron-VariableFont_wght.ttf<br/>font-weight: 400-900"]
    OrbitronStatic["Orbitron-{weight}.ttf<br/>Regular, Medium, SemiBold,<br/>Bold, ExtraBold, Black"]
    
    StyleElement["<style> Element<br/>id='dynamic-fonts'"]
    DocumentHead["document.head"]
    
    FontLoader --> EnvCheck
    EnvCheck --> PathPrefix
    PathPrefix --> FontFaces
    
    FontFaces --> Monoton
    FontFaces --> OrbitronVar
    FontFaces --> OrbitronStatic
    
    FontFaces --> StyleElement
    StyleElement --> DocumentHead
```

**Font Definitions:**

The component creates `@font-face` declarations for:

1. **Monoton Font** ([website/src/components/font-loader.tsx:12-19]())
   - Single weight: normal
   - Display typeface for branding

2. **Orbitron Variable Font** ([website/src/components/font-loader.tsx:21-28]())
   - Weight range: 400-900
   - Format: `truetype-variations`

3. **Orbitron Static Weights** ([website/src/components/font-loader.tsx:30-76]())
   - Regular (400), Medium (500), SemiBold (600)
   - Bold (700), ExtraBold (800), Black (900)
   - Fallbacks for browsers without variable font support

**Environment-Aware Path Resolution:**

```typescript
const isProduction = process.env.NODE_ENV === "production";
const fontPrefix = isProduction ? "/qwen-code-docs" : "";

// Example path: /qwen-code-docs/fonts/Monoton/Monoton-Regular.ttf (production)
//               /fonts/Monoton/Monoton-Regular.ttf (development)
```

**Component Lifecycle:**

The component uses `useEffect` with cleanup to manage the style element ([website/src/components/font-loader.tsx:86-91]()):

```typescript
return () => {
  const existingStyle = document.getElementById("dynamic-fonts");
  if (existingStyle) {
    existingStyle.remove();
  }
};
```

**Sources:** [website/src/components/font-loader.tsx:1-96]()

## Component Styling Integration

All components integrate with the global styling system defined in [website/src/styles/globals.css:1-260](). Key styling classes used across components include:

### Typography Classes

| Class | Purpose | Definition |
|-------|---------|------------|
| `.terminal-text` | Monospace code display | `font-family: "JetBrains Mono", "Fira Code"` |
| `.monoton-font` | Display font for branding | `font-family: "Monoton"` with letter-spacing |
| `.orbitron-font` | UI font | `font-family: "Orbitron"` with letter-spacing |
| `.code-font` | Inline code | Same as `.terminal-text` |

### Visual Effect Classes

| Class | Purpose | Usage |
|-------|---------|-------|
| `.gradient-text` | Purple gradient text | Used in headings (Hero, Features) |
| `.gradient-text-accent` | Orange gradient text | Used for "Claude Code" references |
| `.terminal-glow` | Purple text glow effect | Terminal-style emphasis |
| `.hero-gradient` | Hero section background | Subtle purple accent gradient |
| `.terminal-cursor` | Blinking cursor animation | Terminal prompt simulation |
| `.btn-primary-gradient` | Primary button gradient | Purple gradient with hover effects |

### Comparison Table Classes

| Class | Purpose | Location |
|-------|---------|----------|
| `.comparison-table` | Table container | Rounded corners, shadow |
| `.comparison-table-header` | Header row | Gradient background |
| `.comparison-table-row` | Data row | Hover effect on background |
| `.comparison-category-header` | Category headers | Bold with gradient |
| `.feature-badge-qwen` | Qwen feature badges | Purple gradient background |
| `.feature-badge-claude` | Claude feature badges | Orange gradient background |

**Sources:** [website/src/styles/globals.css:1-260]()

## Component Integration with Nextra

Components integrate with Nextra through several mechanisms:

### Nextra Component Usage

```mermaid
graph TB
    LanguageLayout["LanguageLayout Component"]
    
    NextraLayout["Layout<br/>(nextra-theme-docs)"]
    NextraNavbar["Navbar<br/>(nextra-theme-docs)"]
    NextraHead["Head<br/>(nextra/components)"]
    
    CustomNavbar["CustomNavbar<br/>(custom)"]
    LanguageDropdown["LanguageDropdown<br/>(custom)"]
    
    getPageMap["getPageMap<br/>(nextra/page-map)"]
    PageMap["pageMap Object<br/>(navigation structure)"]
    
    LanguageLayout --> NextraLayout
    LanguageLayout --> CustomNavbar
    LanguageLayout --> getPageMap
    
    CustomNavbar --> LanguageDropdown
    
    getPageMap --> PageMap
    PageMap --> NextraLayout
    
    RootLayout["RootLayout"] --> NextraHead
    
    NextraLayout -.->|"Provides context for"| Sidebar["Sidebar Navigation"]
    NextraLayout -.->|"Renders"| MDXContent["MDX Content"]
```

**Layout Integration:**

The `LanguageLayout` component ([translator/nextra-template/app/[lang]/layout.tsx:29-67]()) integrates Nextra's `Layout` component with custom navigation:

```typescript
const navbar = (
  <Navbar
    logo={<span>Your website</span>}
    projectLink='https://github.com/GraphScope/neug'
  >
    <LanguageDropdown currentLang={lang} />
  </Navbar>
);

return (
  <Layout
    navbar={navbar}
    footer={null}
    docsRepositoryBase='https://github.com/GraphScope/neug/blob/main/doc'
    i18n={i18n}
    sidebar={{ defaultMenuCollapseLevel: 1, autoCollapse: true }}
    pageMap={sourcePageMap}
    nextThemes={{ defaultTheme: "light" }}
  >
    {children}
  </Layout>
);
```

**Page Map Retrieval:**

```typescript
let sourcePageMap = await getPageMap(`/${lang}`);
// Returns navigation structure from _meta.ts files
```

**Head Configuration:**

The `RootLayout` ([website/app/layout.tsx:38-47]()) configures Nextra's `Head` component:

```typescript
<Head
  color={{
    hue: { dark: 248, light: 248 },
    saturation: { dark: 74, light: 74 }
  }}
/>
```

**Sources:** [translator/nextra-template/app/[lang]/layout.tsx:1-78](), [website/app/layout.tsx:1-57]()

## Component Composition Patterns

Components follow consistent composition patterns:

### Section Component Pattern

All marketing section components follow this structure:

1. **Outer `<section>`** - Background gradients, padding
2. **Container `<div>`** - Centered content with max-width
3. **Header Block** - Badge, heading, description
4. **Content Area** - Grid, cards, or custom layout
5. **UI Components** - Card, Badge, Button from Radix UI

**Example from HeroSection:**

```typescript
<section className='relative min-h-screen hero-gradient'>
  {/* Background effects */}
  <div className='container pt-24 mx-auto px-6'>
    <Badge>Your AI Coding Companion</Badge>
    <h1>A coding agent...</h1>
    <p>Subheading...</p>
    {/* Installation command card */}
    {/* Trust indicators */}
  </div>
</section>
```

### Card-Based Layout Pattern

Most content sections use a grid of `Card` components:

```typescript
<div className='grid md:grid-cols-2 gap-8'>
  {items.map((item, index) => (
    <Card key={index} className='p-8 bg-gradient-to-br...'>
      <div className='icon-container'>
        <item.icon className='w-6 h-6' />
      </div>
      <h3>{item.title}</h3>
      <p>{item.description}</p>
    </Card>
  ))}
</div>
```

### Icon-Based Visual System

All components use Lucide React icons for consistent visual language:

- **Navigation**: `BookOpen`, `Github`, `Star`
- **Features**: `Terminal`, `Code2`, `Database`, `Globe`
- **Actions**: `Download`, `Play`, `ArrowRight`, `Copy`
- **Status**: `Check`, `X`, `CheckCircle`
- **UI**: `ChevronDown`, `Search`, `Bug`, `Workflow`

**Sources:** [website/src/components/hero-section.tsx:1-125](), [website/src/components/features-section.tsx:1-142](), [website/src/components/comparison-section.tsx:1-400]()

## Component Dependencies

Components depend on the following external libraries:

| Package | Usage | Components |
|---------|-------|-----------|
| `next` | Routing, Link, Router | CustomNavbar, LanguageDropdown |
| `react` | Core React features | All components |
| `nextra-theme-docs` | Layout, Navbar | LanguageLayout |
| `nextra/components` | Head, Button | RootLayout, CustomNavbar |
| `nextra/page-map` | `getPageMap` function | LanguageLayout |
| `lucide-react` | Icon components | All marketing components |
| `@/components/ui/*` | Radix UI primitives | Card, Badge, Button, Tabs |
| `clsx` / `cn` | Conditional classNames | CustomNavbar, LanguageDropdown |

**UI Component Library:**

The `@/components/ui/*` directory contains Radix UI-based components:
- `button.tsx` - Button primitive
- `card.tsx` - Card container
- `badge.tsx` - Badge/label component
- `tabs.tsx` - Tabbed interface component

These are referenced via path alias `@/components/ui/` in component imports.

**Sources:** [website/src/components/hero-section.tsx:1-13](), [website/src/components/custom-navbar.tsx:1-9](), [website/src/components/installation-section.tsx:1-15]()

## MDX Component Integration

MDX components customize the rendering of documentation content. While the specific implementation files are not provided, the architecture includes:

- **CustomImg** - Environment-aware image path resolution (similar to FontLoader pattern)
- **Custom Code Blocks** - Syntax highlighting with Nextra integration
- **Wrapper Component** - Provides TOC and metadata context

These components are integrated through Nextra's MDX rendering pipeline and customize the default component mapping.

For complete MDX component details, see [MDX Components](#5.4).

**Sources:** Referenced in architecture diagrams, implementation details in child page.

---

# Page: Layout Components

# Layout Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/app/[lang]/[[...mdxPath]]/index.css](website/app/[lang]/[[...mdxPath]]/index.css)
- [website/app/[lang]/[[...mdxPath]]/page.jsx](website/app/[lang]/[[...mdxPath]]/page.jsx)
- [website/app/[lang]/layout.tsx](website/app/[lang]/layout.tsx)
- [website/app/layout.tsx](website/app/layout.tsx)
- [website/src/components/font-loader.tsx](website/src/components/font-loader.tsx)
- [website/src/styles/globals.css](website/src/styles/globals.css)

</details>



## Purpose and Scope

This document details the layout component architecture that structures the Qwen Code documentation website. Layout components provide the application shell, theme integration, and page structure for the Next.js static site. This includes `RootLayout`, `LanguageLayout`, and the integration with Nextra theme components.

For information about styling and theming applied within these layouts, see [Styling and Theming System](#3). For navigation components rendered within the layout, see [Navigation Components](#5.3). For MDX-specific rendering logic, see [MDX Content Rendering](#4.2).

## Layout Component Hierarchy

The layout system follows Next.js App Router conventions with nested layouts providing progressive enhancement of functionality. The root layout establishes global configuration, the language layout adds internationalization support, and individual pages render within these wrappers.

```mermaid
graph TD
    HTML["html element<br/>(suppressHydrationWarning)"]
    Head["Head Component<br/>(nextra/components)"]
    Body["body element"]
    FontLoader["FontLoader Component<br/>(client-side)"]
    RootLayout["RootLayout<br/>(app/layout.tsx)"]
    LanguageLayout["LanguageLayout<br/>(app/[lang]/layout.tsx)"]
    NextraLayout["Layout Component<br/>(nextra-theme-docs)"]
    CustomNavbar["Navbar with<br/>CustomNavbar + LanguageDropdown"]
    PageWrapper["Wrapper Component<br/>(mdx-components)"]
    MDXContent["MDXContent<br/>(rendered page)"]
    
    HTML --> Head
    HTML --> Body
    Body --> FontLoader
    Body --> RootLayout
    RootLayout --> LanguageLayout
    LanguageLayout --> NextraLayout
    NextraLayout --> CustomNavbar
    NextraLayout --> PageWrapper
    PageWrapper --> MDXContent
    
    style RootLayout fill:#f0f0f0
    style LanguageLayout fill:#f0f0f0
    style NextraLayout fill:#f0f0f0
```

Sources: [website/app/layout.tsx:35-56](), [website/app/[lang]/layout.tsx:17-89](), [website/app/[lang]/[[...mdxPath]]/page.jsx:27-39]()

## RootLayout Component

The `RootLayout` component serves as the outermost application wrapper, establishing the HTML document structure and global configuration.

### Component Structure

| Aspect | Implementation |
|--------|---------------|
| **Location** | `website/app/layout.tsx` |
| **Type** | Server Component (FC<LayoutProps>) |
| **Key Features** | HTML setup, hydration control, theme configuration, global metadata |
| **Renders** | `<html>`, `<Head>`, `<body>`, `<FontLoader>` |

The component receives `children` as a `ReactNode` prop and wraps them in the base HTML structure:

```mermaid
graph LR
    RootLayout["RootLayout Function"]
    Props["Props: { children }"]
    HTML["Returns JSX:<br/>html → Head + body"]
    FontLoader["FontLoader injected<br/>into body"]
    Children["children prop<br/>rendered in body"]
    
    Props --> RootLayout
    RootLayout --> HTML
    HTML --> FontLoader
    HTML --> Children
    
    style RootLayout fill:#f0f0f0
```

Sources: [website/app/layout.tsx:35-56]()

### HTML Element Configuration

The `html` element includes `suppressHydrationWarning` to prevent React hydration warnings when client-side theme detection modifies the DOM [website/app/layout.tsx:37](). This is necessary because the Nextra theme system may add or modify attributes during hydration.

### Head Component Integration

The `Head` component from `nextra/components` configures theme colors with specific hue and saturation values:

- **Hue**: 248 (purple tone) for both light and dark modes
- **Saturation**: 74% for both modes

These values align with the purple-themed color scheme defined in the global CSS variables [website/app/layout.tsx:38-47]().

### Metadata Configuration

The `metadata` export defines Next.js metadata for SEO and social sharing:

| Property | Value |
|----------|-------|
| **description** | "x" (placeholder) |
| **title.template** | "%s \| " (page title template) |
| **metadataBase** | https://swr.vercel.app |
| **twitter.site** | @qwenLLM |
| **appleWebApp.title** | "Qwen Code" |

Sources: [website/app/layout.tsx:9-29]()

### FontLoader Integration

The `FontLoader` component is rendered within the `body` element to inject font definitions client-side [website/app/layout.tsx:49](). This component uses `useEffect` to dynamically create `@font-face` rules for Monoton and Orbitron fonts with environment-aware paths. See [Font Loading System](#3.2) for details.

Sources: [website/app/layout.tsx:1-57](), [website/src/components/font-loader.tsx:1-96]()

## LanguageLayout Component

The `LanguageLayout` component handles language-specific routing and integrates the Nextra documentation theme with custom navigation.

### Component Signature

```mermaid
graph TD
    LayoutProps["LayoutProps Interface"]
    Children["children: ReactNode"]
    Params["params: Promise<{lang: string}>"]
    AsyncFC["async FC<LayoutProps>"]
    
    Children --> LayoutProps
    Params --> LayoutProps
    LayoutProps --> AsyncFC
    
    style LayoutProps fill:#f0f0f0
```

The component is an async function component that awaits the `params` promise to extract the `lang` parameter [website/app/[lang]/layout.tsx:17-18]().

Sources: [website/app/[lang]/layout.tsx:10-15]()

### PageMap Retrieval

The component fetches the navigation structure using `getPageMap` from `nextra/page-map`:

```javascript
let sourcePageMap = await getPageMap(`/${lang}`);
```

This function reads the `_meta.ts` files for the specified language to build the sidebar navigation tree [website/app/[lang]/layout.tsx:21]().

### Navbar Configuration

The custom navbar integrates the Qwen Code logo, project link, and language selector:

```mermaid
graph LR
    Navbar["Navbar Component<br/>(nextra-theme-docs)"]
    Logo["Logo Prop:<br/>Qwen icon + text"]
    ProjectLink["projectLink:<br/>GitHub repository"]
    Children["Children:<br/>LanguageDropdown"]
    
    Logo --> Navbar
    ProjectLink --> Navbar
    Children --> Navbar
    
    style Navbar fill:#f0f0f0
```

**Logo Structure**: 
- Qwen icon from Aliyun CDN (32x32)
- "Qwen" text span
- "Code" text span
- Responsive: text hidden on mobile with `max-md:hidden`

[website/app/[lang]/layout.tsx:33-61]()

**Project Link**: `https://github.com/QwenLM/qwen-code` [website/app/[lang]/layout.tsx:57]()

**Language Selector**: `LanguageDropdown` component receives `currentLang` prop [website/app/[lang]/layout.tsx:59]()

Sources: [website/app/[lang]/layout.tsx:32-61]()

### Layout Component Props

The Nextra `Layout` component receives comprehensive configuration:

| Prop | Value | Purpose |
|------|-------|---------|
| **navbar** | Custom navbar element | Overrides default navbar |
| **footer** | `null` | Disables footer |
| **docsRepositoryBase** | GitHub docs path | "Edit this page" links |
| **i18n** | Array of 6 locales | Language configuration |
| **sidebar.defaultMenuCollapseLevel** | 1 | Default collapse depth |
| **sidebar.autoCollapse** | `true` | Auto-collapse behavior |
| **pageMap** | `sourcePageMap` | Navigation structure |
| **nextThemes.defaultTheme** | "light" | Default theme mode |

Sources: [website/app/[lang]/layout.tsx:64-86]()

### I18n Configuration

The i18n array defines all supported languages:

```mermaid
graph TD
    I18nArray["i18n Array"]
    EN["{ locale: 'en', name: 'English' }"]
    ZH["{ locale: 'zh', name: '中文' }"]
    DE["{ locale: 'de', name: 'Deutsch' }"]
    FR["{ locale: 'fr', name: 'Français' }"]
    RU["{ locale: 'ru', name: 'Русский' }"]
    JA["{ locale: 'ja', name: '日本語' }"]
    
    I18nArray --> EN
    I18nArray --> ZH
    I18nArray --> DE
    I18nArray --> FR
    I18nArray --> RU
    I18nArray --> JA
    
    style I18nArray fill:#f0f0f0
```

Sources: [website/app/[lang]/layout.tsx:69-76]()

## Page Rendering and Wrapper Component

Individual MDX pages are rendered through the page component with metadata and table of contents support.

### Static Generation Flow

```mermaid
graph TD
    GenerateStaticParams["generateStaticParams<br/>function"]
    GenerateParamsFor["generateStaticParamsFor('mdxPath')<br/>(nextra/pages)"]
    Filter["Filter out image files<br/>(.png, .jpg, etc.)"]
    Params["Return params array<br/>[{mdxPath, lang}]"]
    
    GenerateStaticParams --> GenerateParamsFor
    GenerateParamsFor --> Filter
    Filter --> Params
    
    style GenerateStaticParams fill:#f0f0f0
```

The `generateStaticParams` function creates routes for all MDX files while excluding image assets [website/app/[lang]/[[...mdxPath]]/page.jsx:5-15]().

Sources: [website/app/[lang]/[[...mdxPath]]/page.jsx:5-15]()

### Metadata Generation

The `generateMetadata` async function imports the page and extracts metadata for SEO:

```javascript
const { metadata } = await importPage(params.mdxPath, params.lang);
return metadata;
```

[website/app/[lang]/[[...mdxPath]]/page.jsx:18-22]()

### Page Component Rendering

The page component orchestrates MDX content rendering with context:

```mermaid
graph LR
    Page["Page async function"]
    ImportPage["importPage<br/>(nextra/pages)"]
    Result["{ default: MDXContent,<br/>toc, metadata, sourceCode }"]
    Wrapper["Wrapper Component<br/>(from mdx-components)"]
    Render["Render MDXContent<br/>with props"]
    
    Page --> ImportPage
    ImportPage --> Result
    Result --> Wrapper
    Wrapper --> Render
    
    style Page fill:#f0f0f0
    style Wrapper fill:#f0f0f0
```

Sources: [website/app/[lang]/[[...mdxPath]]/page.jsx:27-39]()

### Wrapper Component Context

The `Wrapper` component (obtained from `getMDXComponents().wrapper`) provides:
- Table of contents (`toc`)
- Page metadata (`metadata`)
- Source code (`sourceCode`)

These are passed as props to wrap the `MDXContent` component [website/app/[lang]/[[...mdxPath]]/page.jsx:25-36]().

Sources: [website/app/[lang]/[[...mdxPath]]/page.jsx:1-40]()

## Nextra Theme Integration

The layout system integrates with Nextra's documentation theme to provide a complete documentation experience.

### Component Import Structure

```mermaid
graph TD
    NextraThemeDocs["nextra-theme-docs<br/>package"]
    Layout["Layout Component"]
    Link["Link Component"]
    Navbar["Navbar Component"]
    NextraComponents["nextra/components<br/>package"]
    Banner["Banner Component"]
    Head["Head Component"]
    NextraPageMap["nextra/page-map<br/>package"]
    GetPageMap["getPageMap Function"]
    
    NextraThemeDocs --> Layout
    NextraThemeDocs --> Link
    NextraThemeDocs --> Navbar
    NextraComponents --> Banner
    NextraComponents --> Head
    NextraPageMap --> GetPageMap
    
    style NextraThemeDocs fill:#f0f0f0
    style NextraComponents fill:#f0f0f0
```

Sources: [website/app/[lang]/layout.tsx:3-6]()

### Theme Styling

The Nextra theme stylesheet is imported in both the root layout and page-specific styles:

- Global import: `@import "nextra-theme-docs/style.css";` [website/src/styles/globals.css:3]()
- Page import: `@import "nextra-theme-docs/style.css";` [website/app/[lang]/[[...mdxPath]]/index.css:3]()

This provides the base documentation theme styles that are extended with custom CSS variables and utility classes.

### Sidebar Configuration

The Nextra `Layout` component's sidebar receives configuration:

| Configuration | Value | Effect |
|--------------|-------|--------|
| `defaultMenuCollapseLevel` | 1 | Only top-level items expanded by default |
| `autoCollapse` | `true` | Automatically collapse other sections when one is opened |

Sources: [website/app/[lang]/layout.tsx:77-80]()

## Style Integration

Layout components load and apply styles through multiple mechanisms.

### CSS Import Chain

```mermaid
graph TD
    GlobalsCSS["globals.css<br/>(imported by RootLayout)"]
    Tailwind["@import 'tailwindcss'"]
    TWAnimate["@import 'tw-animate-css'"]
    NextraTheme["@import 'nextra-theme-docs/style.css'"]
    GoogleFonts["@import Google Fonts<br/>(JetBrains Mono, Fira Code)"]
    CustomStyles["Custom CSS:<br/>variables, animations, utilities"]
    
    GlobalsCSS --> Tailwind
    GlobalsCSS --> TWAnimate
    GlobalsCSS --> NextraTheme
    GlobalsCSS --> GoogleFonts
    GlobalsCSS --> CustomStyles
    
    style GlobalsCSS fill:#f0f0f0
```

Sources: [website/src/styles/globals.css:1-10]()

### CSS Variables Scope

The root layout enables CSS custom properties defined in `globals.css`:

**Light Mode Variables** (`:root` scope):
- Background: `oklch(1 0 0)` (pure white)
- Foreground: `oklch(0.145 0 0)` (near black)
- Primary: `oklch(0.205 0 0)` (dark gray)

**Dark Mode Variables** (`.dark` scope):
- Background: `oklch(0.145 0 0)` (near black)
- Foreground: `oklch(0.985 0 0)` (near white)
- Primary: `oklch(0.922 0 0)` (light gray)

[website/src/styles/globals.css:192-259]()

Sources: [website/src/styles/globals.css:1-260]()

## Layout Component Data Flow

The complete data flow from URL to rendered page:

```mermaid
graph TB
    URL["URL: /[lang]/[[...mdxPath]]"]
    NextJSRouter["Next.js App Router"]
    RootLayout["RootLayout<br/>Execute"]
    HeadRender["Head Component<br/>Theme config"]
    FontLoaderMount["FontLoader<br/>useEffect hook"]
    FontInject["Inject @font-face<br/>into document.head"]
    LangLayoutExecute["LanguageLayout<br/>Execute (async)"]
    GetPageMapCall["await getPageMap(lang)"]
    PageMapData["PageMap data<br/>(navigation structure)"]
    LayoutRender["Nextra Layout<br/>Render with config"]
    NavbarRender["Render Navbar<br/>+ LanguageDropdown"]
    PageExecute["Page Component<br/>Execute (async)"]
    ImportPageCall["await importPage(mdxPath, lang)"]
    MDXData["{ MDXContent, toc,<br/>metadata, sourceCode }"]
    WrapperRender["Wrapper Component<br/>with context"]
    MDXRender["MDXContent<br/>Final render"]
    
    URL --> NextJSRouter
    NextJSRouter --> RootLayout
    RootLayout --> HeadRender
    RootLayout --> FontLoaderMount
    FontLoaderMount --> FontInject
    RootLayout --> LangLayoutExecute
    LangLayoutExecute --> GetPageMapCall
    GetPageMapCall --> PageMapData
    PageMapData --> LayoutRender
    LayoutRender --> NavbarRender
    LayoutRender --> PageExecute
    PageExecute --> ImportPageCall
    ImportPageCall --> MDXData
    MDXData --> WrapperRender
    WrapperRender --> MDXRender
    
    style RootLayout fill:#f0f0f0
    style LangLayoutExecute fill:#f0f0f0
    style PageExecute fill:#f0f0f0
```

Sources: [website/app/layout.tsx:35-56](), [website/app/[lang]/layout.tsx:17-89](), [website/app/[lang]/[[...mdxPath]]/page.jsx:27-39]()

---

# Page: Marketing Components

# Marketing Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/src/components/comparison-section.tsx](website/src/components/comparison-section.tsx)
- [website/src/components/cta-section.tsx](website/src/components/cta-section.tsx)
- [website/src/components/features-section.tsx](website/src/components/features-section.tsx)
- [website/src/components/hero-section.tsx](website/src/components/hero-section.tsx)
- [website/src/components/installation-section.tsx](website/src/components/installation-section.tsx)
- [website/src/components/product-highlights.tsx](website/src/components/product-highlights.tsx)
- [website/src/components/usage-examples.tsx](website/src/components/usage-examples.tsx)
- [website/src/page/index.tsx](website/src/page/index.tsx)

</details>



## Purpose and Scope

This document describes the React component system used to build the landing page for the Qwen Code documentation website. The marketing components provide an engaging introduction to the Qwen Code CLI tool through sections including hero banners, feature lists, comparisons, installation guides, and usage examples.

These components are distinct from layout infrastructure (see [Layout Components](#5.1)), navigation elements (see [Navigation Components](#5.3)), and documentation rendering components (see [MDX Components](#5.4)). The marketing components are specifically designed for the landing page at `/` and focus on presenting product value to prospective users.

Sources: [website/src/page/index.tsx:1-50]()

## Landing Page Architecture

The landing page is composed of multiple independent marketing sections that are assembled in `Index` component. Each section is a self-contained React component with its own styling and content structure.

### Component Composition Diagram

```mermaid
graph TB
    Index["Index Component<br/>(website/src/page/index.tsx)"]
    CustomNavbar["CustomNavbar"]
    HeroSection["HeroSection<br/>(hero-section.tsx)"]
    FeaturesSection["FeaturesSection<br/>(features-section.tsx)"]
    ComparisonSection["ComparisonSection<br/>(comparison-section.tsx)"]
    UsageExamples["UsageExamples<br/>(usage-examples.tsx)"]
    ProductHighlights["ProductHighlights<br/>(product-highlights.tsx)"]
    
    Index --> CustomNavbar
    Index --> HeroSection
    Index --> FeaturesSection
    Index --> ComparisonSection
    Index --> UsageExamples
    Index --> ProductHighlights
    
    subgraph "UI Component Library"
        Button["Button<br/>(ui/button)"]
        Badge["Badge<br/>(ui/badge)"]
        Card["Card<br/>(ui/card)"]
        Tabs["Tabs<br/>(ui/tabs)"]
    end
    
    HeroSection --> Button
    HeroSection --> Badge
    FeaturesSection --> Card
    FeaturesSection --> Badge
    ComparisonSection --> Card
    ComparisonSection --> Badge
    UsageExamples --> Card
    UsageExamples --> Badge
    ProductHighlights -.->|Embedded in| InstallationSection
```

Sources: [website/src/page/index.tsx:11-46]()

### Rendering Order

The `Index` component renders marketing sections in the following sequence:

| Order | Component | Purpose |
|-------|-----------|---------|
| 1 | `CustomNavbar` | Top navigation with logo and GitHub link |
| 2 | `HeroSection` | Main value proposition and installation command |
| 3 | `FeaturesSection` | Core product features and benefits |
| 4 | `ComparisonSection` | Side-by-side comparison with Claude Code |
| 5 | `UsageExamples` | Real-world use case examples |
| 6 | `ProductHighlights` | Final value proposition highlights |

Note that `InstallationSection` and `CTASection` are defined but not currently rendered in the main landing page.

Sources: [website/src/page/index.tsx:40-45]()

## HeroSection Component

The `HeroSection` is the primary landing section featuring the main headline, installation instructions, and trust indicators.

### Component Structure

```mermaid
graph TB
    HeroSection["HeroSection<br/>(hero-section.tsx:15)"]
    
    subgraph "Visual Elements"
        GradientBg["Gradient Background<br/>hero-gradient class"]
        RadialGradient["Radial Gradient Overlay<br/>ellipse_at_center"]
        AnimatedBlobs["Animated Blur Blobs<br/>violet/purple gradients"]
    end
    
    subgraph "Content Sections"
        Badge["Badge<br/>Terminal icon + text"]
        MainHeading["Main Heading<br/>gradient-text + foreground"]
        Subheading["Subheading<br/>text-muted-foreground"]
        TerminalBox["Terminal Command Box<br/>Installation demo"]
        TrustIndicators["Trust Indicators<br/>Stars, Forks, Users"]
    end
    
    HeroSection --> GradientBg
    HeroSection --> RadialGradient
    HeroSection --> AnimatedBlobs
    HeroSection --> Badge
    HeroSection --> MainHeading
    HeroSection --> Subheading
    HeroSection --> TerminalBox
    HeroSection --> TrustIndicators
    
    TerminalBox --> TerminalDots["Terminal Dots<br/>red, yellow, green"]
    TerminalBox --> InstallCmd["npm install command"]
    TerminalBox --> QwenLogo["ASCII Art Logo"]
    TerminalBox --> PromptCursor["Animated Cursor"]
```

Sources: [website/src/components/hero-section.tsx:15-124]()

### Content Details

**Headline Structure:**
- Primary text: "A coding agent" (styled with `gradient-text`)
- Secondary text: "that lives in the digital world" (styled with `text-foreground`)

The headline uses a two-part structure inspired by Claude Code's marketing style.

Sources: [website/src/components/hero-section.tsx:34-40]()

**Terminal Demo Box:**

The terminal box simulates an installation and startup sequence:

1. Terminal window chrome with colored dots (lines 51-57)
2. User prompt showing `npm install -g @qwen-code/qwen-code` (lines 61-68)
3. Success indicator (line 70-72)
4. Second prompt running `qwen` command (lines 73-79)
5. ASCII art banner for Qwen (lines 80-87)
6. Welcome message (lines 88-90)
7. Interactive prompt with animated cursor (lines 91-97)

Sources: [website/src/components/hero-section.tsx:49-104]()

**Trust Indicators:**

Three metric badges displayed at the bottom:
- "14.4k+ GitHub Stars" with `Star` icon
- "1.1k Forks" with `GitFork` icon
- "10k+ Active Users" with `Zap` icon

Sources: [website/src/components/hero-section.tsx:107-120]()

### Styling Patterns

The component uses several visual techniques:

| Pattern | Implementation | Location |
|---------|---------------|----------|
| Gradient background | `hero-gradient` class on section | Line 17 |
| Radial overlay | Absolute positioned div with radial-gradient | Line 19 |
| Animated blobs | Two positioned divs with `blur-3xl` and `animate-pulse` | Lines 20-21 |
| Terminal aesthetic | Black background, terminal-text font, colored prompts | Lines 60-98 |
| Cursor animation | `animate-pulse` on pipe character | Line 94-96 |

Sources: [website/src/components/hero-section.tsx:17-21](), [website/src/components/hero-section.tsx:60-98]()

## FeaturesSection Component

The `FeaturesSection` displays core product capabilities and architectural benefits in a grid layout.

### Feature Data Structure

```mermaid
graph LR
    FeaturesSection["FeaturesSection<br/>(features-section.tsx:69)"]
    
    subgraph "Core Features Array"
        F1["Interactive REPL<br/>Terminal icon<br/>violet theme"]
        F2["File System Ops<br/>FileText icon<br/>purple theme"]
        F3["SubAgent Support<br/>Database icon<br/>indigo theme"]
        F4["Multiple AI Models<br/>Globe icon<br/>violet theme"]
    end
    
    subgraph "Architecture Features Array"
        A1["Free & Open Source<br/>Shield icon"]
        A2["Easy Installation<br/>Zap icon"]
    end
    
    FeaturesSection --> F1
    FeaturesSection --> F2
    FeaturesSection --> F3
    FeaturesSection --> F4
    FeaturesSection --> A1
    FeaturesSection --> A2
```

Sources: [website/src/components/features-section.tsx:19-67]()

### Feature Configuration

Each feature in the `features` array contains:

| Property | Type | Purpose |
|----------|------|---------|
| `icon` | `LucideIcon` | Icon component from lucide-react |
| `title` | `string` | Feature heading |
| `description` | `string` | Feature explanation |
| `color` | `string` | Tailwind text color class |
| `bgColor` | `string` | Tailwind background color class |

Example from the Interactive REPL feature:
```typescript
{
  icon: Terminal,
  title: "Interactive REPL Environment",
  description: "Experience a rich, interactive Read-Eval-Print Loop...",
  color: "text-violet-600",
  bgColor: "bg-violet-500/10"
}
```

Sources: [website/src/components/features-section.tsx:19-52]()

### Rendering Logic

The component renders in three sections:

1. **Header Section** (lines 74-91): Badge, headline with gradient text, and description
2. **Core Features Grid** (lines 94-115): 2-column grid (`md:grid-cols-2`) of feature cards with hover effects
3. **Architecture Features** (lines 118-137): 2-column grid of architectural benefit cards

Each card includes:
- Icon container with themed background (lines 100-104)
- Title as h3 element (lines 106-108)
- Description paragraph (lines 110-112)

Hover effects applied:
- `hover:border-violet-500/20` - Border color change
- `hover:shadow-lg hover:shadow-violet-500/10` - Shadow on hover
- `transform hover:-translate-y-1` - Lift animation
- `group-hover:scale-110` - Icon scaling

Sources: [website/src/components/features-section.tsx:94-137]()

## ComparisonSection Component

The `ComparisonSection` provides a detailed side-by-side feature comparison between Qwen Code and Claude Code.

### Comparison Data Model

```mermaid
graph TB
    ComparisonFeatures["comparisonFeatures array<br/>(comparison-section.tsx:20)"]
    
    subgraph "Categories"
        Cat1["Core Features<br/>Code2 icon<br/>12 features"]
        Cat2["Cost & Authentication<br/>Key icon<br/>5 features"]
        Cat3["Development Tools<br/>Terminal icon<br/>5 features"]
        Cat4["Deployment & Support<br/>Cloud icon<br/>5 features"]
    end
    
    ComparisonFeatures --> Cat1
    ComparisonFeatures --> Cat2
    ComparisonFeatures --> Cat3
    ComparisonFeatures --> Cat4
    
    subgraph "Feature Properties"
        FeatureName["name: string"]
        QwenStatus["qwen: boolean | string"]
        ClaudeStatus["claude: boolean | string"]
    end
    
    Cat1 --> FeatureName
    Cat1 --> QwenStatus
    Cat1 --> ClaudeStatus
```

Sources: [website/src/components/comparison-section.tsx:20-180]()

### Feature Status Values

The comparison uses multiple value types for feature support:

| Value Type | Meaning | Rendering |
|------------|---------|-----------|
| `true` | Feature supported | Green check icon (`Check`) |
| `false` | Feature not supported | Red X icon (`X`) |
| `"todo"` | Planned feature | Badge with "todo" text (amber) |
| `"limited"` | Partial support | Badge with "limited" text (amber) |
| `"2000/day"` | Specific limit | Green badge with text |
| `"manual"` | Manual process | Badge (amber) |
| `"community"` | Community support | Badge (amber) |

The `getFeatureIcon` function handles rendering logic:

Sources: [website/src/components/comparison-section.tsx:182-203]()

### Layout Structure

The section uses a two-column layout with cards for each product:

**Qwen Code Card** (lines 232-325):
- Violet/purple gradient theme (`from-violet-500/5 to-purple-500/5`)
- Badge: "⭐ Free & Open Source,Worth Waiting!"
- Terminal icon with violet theme
- Benefits list highlighting:
  - Free 2000 daily requests via QwenChat OAuth
  - OpenAI protocol compatibility
  - SubAgent support
  - Fully open source

**Claude Code Card** (lines 327-394):
- Orange/red gradient theme (`from-orange-500/5 to-red-500/5`)
- Badge: "🏆 Commercial Solution, Recommended!"
- Zap icon with orange theme
- "Best For" list highlighting:
  - Enterprise teams
  - Deep IDE integration
  - Professional support

Sources: [website/src/components/comparison-section.tsx:232-394]()

### Category Rendering

Each category within the cards follows this structure:

```mermaid
graph LR
    Category["Category Section"]
    CategoryHeader["Category Header<br/>Icon + Title"]
    FeatureList["Feature List<br/>space-y-3"]
    
    Category --> CategoryHeader
    Category --> FeatureList
    
    FeatureList --> FeatureRow1["Feature Row<br/>name + status icon"]
    FeatureList --> FeatureRow2["Feature Row<br/>name + status icon"]
    FeatureList --> FeatureRowN["..."]
```

Each feature row displays:
- Left: Feature name in small font-medium text
- Right: Status icon (via `getFeatureIcon()`)

Sources: [website/src/components/comparison-section.tsx:250-276](), [website/src/components/comparison-section.tsx:344-370]()

## InstallationSection Component

The `InstallationSection` provides installation instructions through a tabbed interface, with the `ProductHighlights` component embedded within it.

### Tab Structure

```mermaid
graph TB
    InstallationSection["InstallationSection<br/>(installation-section.tsx:17)"]
    
    Tabs["Tabs Component<br/>defaultValue='npm'"]
    TabsList["TabsList<br/>grid-cols-2"]
    
    NPMTab["NPM Install Tab<br/>Download icon"]
    SourceTab["From Source Tab<br/>GitBranch icon"]
    
    InstallationSection --> Tabs
    Tabs --> TabsList
    TabsList --> NPMTab
    TabsList --> SourceTab
    
    NPMContent["TabsContent value='npm'<br/>Card with install commands"]
    SourceContent["TabsContent value='source'<br/>Card with git clone steps"]
    ProductHighlights["ProductHighlights<br/>Embedded after tabs"]
    
    Tabs --> NPMContent
    Tabs --> SourceContent
    Tabs --> ProductHighlights
```

Sources: [website/src/components/installation-section.tsx:17-142]()

### NPM Installation Tab

Content structure (lines 55-88):

1. **Card Header**: Terminal icon with title "Install via NPM" and subtitle
2. **Command Display Box**: 
   - Background: `bg-background/80`
   - Commands shown:
     - `npm install -g @qwen-code/qwen-code@latest`
     - `qwen --version`
   - Copy button for each command
3. **Requirements Note**: "Requires Node.js version 20 or higher" with CheckCircle icon

Sources: [website/src/components/installation-section.tsx:55-88]()

### Source Installation Tab

Content structure (lines 91-133):

1. **Card Header**: GitBranch icon with title "Build from Source"
2. **Command Sequence**:
   - `git clone https://github.com/QwenLM/qwen-code.git`
   - `cd qwen-code`
   - `npm install`
   - `npm install -g .`
3. **Benefits Note**: "Get the latest features and contribute to development"

Sources: [website/src/components/installation-section.tsx:91-133]()

## ProductHighlights Component

The `ProductHighlights` component is a simple promotional banner displaying key product benefits.

### Component Structure

```mermaid
graph TB
    ProductHighlights["ProductHighlights<br/>(product-highlights.tsx:3)"]
    
    Container["Gradient Container<br/>violet/purple gradient<br/>rounded-2xl border"]
    Heading["Heading<br/>Ready to Transform Your<br/>Development Workflow?"]
    Description["Description<br/>Join thousands of developers..."]
    BenefitsList["Benefits List<br/>flex row/col responsive"]
    
    ProductHighlights --> Container
    Container --> Heading
    Container --> Description
    Container --> BenefitsList
    
    BenefitsList --> Benefit1["2,000 free daily requests<br/>CheckCircle icon"]
    BenefitsList --> Benefit2["No credit card required<br/>CheckCircle icon"]
    BenefitsList --> Benefit3["MIT licensed<br/>CheckCircle icon"]
```

Sources: [website/src/components/product-highlights.tsx:1-31]()

### Styling Details

The component uses:
- Gradient background: `from-violet-500/10 to-purple-500/10`
- Border: `border-violet-500/20`
- Text colors: `text-violet-600` for benefits

The layout responds to screen size with `flex-col sm:flex-row` to stack benefits vertically on mobile.

Sources: [website/src/components/product-highlights.tsx:6-27]()

## UsageExamples Component

The `UsageExamples` component showcases real-world use cases through categorized example prompts.

### Example Categories

```mermaid
graph TB
    UsageExamples["UsageExamples<br/>(usage-examples.tsx:66)"]
    
    Examples["examples array<br/>4 categories"]
    
    Examples --> Cat1["Code Exploration<br/>Search icon<br/>violet theme<br/>4 prompts"]
    Examples --> Cat2["Development<br/>Code icon<br/>purple theme<br/>4 prompts"]
    Examples --> Cat3["Automation<br/>Workflow icon<br/>indigo theme<br/>4 prompts"]
    Examples --> Cat4["Debugging<br/>Bug icon<br/>violet theme<br/>4 prompts"]
    
    Cat1 --> P1["Describe architecture"]
    Cat1 --> P2["Key dependencies"]
    Cat1 --> P3["Find API endpoints"]
    Cat1 --> P4["Generate dependency graph"]
```

Sources: [website/src/components/usage-examples.tsx:15-64]()

### Example Data Structure

Each category object contains:

| Property | Type | Example Value |
|----------|------|---------------|
| `category` | `string` | "Code Exploration" |
| `icon` | `LucideIcon` | `Search` |
| `color` | `string` | "text-violet-600" |
| `bgColor` | `string` | "bg-violet-500/10" |
| `items` | `string[]` | Array of 4 example prompts |

Sources: [website/src/components/usage-examples.tsx:15-64]()

### Rendering Implementation

The grid layout (lines 96-128):
- 2-column grid on medium+ screens (`md:grid-cols-2`)
- Each card has hover effects: lift animation, shadow, border color change
- Items within each category are displayed with:
  - ChevronRight icon
  - Monospace font (`font-mono`)
  - Hover effect changing text from muted to foreground color

Background decorations include:
- Gradient overlays (line 70)
- Positioned blur blobs for visual interest (lines 71-72)

Sources: [website/src/components/usage-examples.tsx:68-131]()

## CTASection Component

The `CTASection` provides final call-to-action elements, though it's currently not rendered in the main Index page.

### Content Structure

```mermaid
graph TB
    CTASection["CTASection<br/>(cta-section.tsx:13)"]
    
    Badge["Badge<br/>Ready to Start Coding with AI?"]
    Heading["Heading<br/>Transform Your<br/>Development Workflow"]
    Description["Description paragraph"]
    FeaturesList["Features List<br/>4 checkmarks"]
    CTAButtons["CTA Buttons<br/>2 buttons"]
    Stats["Statistics Display<br/>4 metrics"]
    
    CTASection --> Badge
    CTASection --> Heading
    CTASection --> Description
    CTASection --> FeaturesList
    CTASection --> CTAButtons
    CTASection --> Stats
    
    CTAButtons --> PrimaryBtn["Start Free Now<br/>Terminal icon<br/>gradient-primary"]
    CTAButtons --> SecondaryBtn["Star on GitHub<br/>Github icon<br/>outline variant"]
    
    Stats --> Stat1["10.4k+ GitHub Stars"]
    Stats --> Stat2["753 Forks"]
    Stats --> Stat3["2k+ Daily Users"]
    Stats --> Stat4["MIT License"]
```

Sources: [website/src/components/cta-section.tsx:13-116]()

### Features List

Four key benefits displayed with CheckCircle icons:
1. "2,000 free requests daily"
2. "No credit card required"
3. "Open source & MIT licensed"
4. "Works with any codebase"

Sources: [website/src/components/cta-section.tsx:46-63]()

### Call-to-Action Buttons

**Primary Button** (lines 67-74):
- `gradient-primary` background class
- Terminal icon
- "Start Free Now" text
- ArrowRight icon with hover translation effect

**Secondary Button** (lines 76-84):
- Outline variant
- Github icon
- "Star on GitHub" text
- Star icon with fill-on-hover effect

Sources: [website/src/components/cta-section.tsx:66-85]()

### Statistics Display

Four metrics shown at the bottom:

| Metric | Value | Theme Color |
|--------|-------|-------------|
| GitHub Stars | 10.4k+ | `text-primary` |
| Forks | 753 | `text-accent-blue` |
| Daily Users | 2k+ | `text-accent-purple` |
| License | MIT | `text-accent-orange` |

Sources: [website/src/components/cta-section.tsx:88-111]()

## Common Styling Patterns

All marketing components share consistent styling approaches:

### Color Theming

| Element | Primary Color | Secondary Color |
|---------|---------------|-----------------|
| Qwen Code brand | Violet (`violet-500`, `violet-600`) | Purple (`purple-500`, `purple-600`) |
| Claude Code brand | Orange (`orange-500`, `orange-600`) | Red (`red-500`) |
| Backgrounds | Low opacity violet/purple | Gradients with transparency |
| Icons | Themed to match section | Often same as primary color |

### Layout Patterns

**Section Structure:**
1. Gradient background layer (often `bg-gradient-to-b`)
2. Container with max-width and padding
3. Centered text header with Badge
4. Grid of cards or content (typically 2-column on md+)

**Card Styling:**
- Border with low opacity themed color
- Gradient background (`from-card to-card/50`)
- Hover effects: border intensification, shadow, lift transform
- Icon container with themed background
- Heading and description text

Sources: [website/src/components/features-section.tsx:71-139](), [website/src/components/comparison-section.tsx:207-226]()

### Interactive Effects

Common hover effects applied across components:

| Effect | Implementation | Purpose |
|--------|---------------|---------|
| Border highlight | `hover:border-violet-500/20` → `hover:border-violet-500/40` | Visual feedback |
| Shadow | `hover:shadow-lg hover:shadow-violet-500/10` | Elevation effect |
| Lift | `hover:-translate-y-1` | Card interaction |
| Icon scale | `group-hover:scale-110` | Attention to icon |
| Arrow translation | `group-hover:translate-x-1` | Direction cue |

All transitions use `transition-all duration-300` for smooth animations.

Sources: [website/src/components/features-section.tsx:98-104](), [website/src/components/usage-examples.tsx:100-107]()

## Component Dependencies

The marketing components rely on shared UI primitives from the project's component library:

### Radix UI Components

| Component | Source | Used By |
|-----------|--------|---------|
| `Button` | `@/components/ui/button` | HeroSection, InstallationSection, CTASection |
| `Badge` | `@/components/ui/badge` | All sections for labels |
| `Card` | `@/components/ui/card` | FeaturesSection, ComparisonSection, UsageExamples, InstallationSection |
| `Tabs`, `TabsContent`, `TabsList`, `TabsTrigger` | `@/components/ui/tabs` | InstallationSection |

### Lucide React Icons

Extensive use of icons from `lucide-react` for visual elements:
- Terminal, Code2, Workflow, Bug (category icons)
- Check, X, CheckCircle (status indicators)
- Star, GitFork, Zap (metrics and features)
- Download, GitBranch, Github, Globe, Shield, Key, Users, Cloud, Settings (various contexts)

Sources: [website/src/components/hero-section.tsx:1-13](), [website/src/components/features-section.tsx:1-17](), [website/src/components/comparison-section.tsx:1-18]()

## Integration with Main Application

The marketing components are rendered exclusively on the root landing page. The `Index` component imports and composes them:

```mermaid
graph LR
    IndexRoute["/[lang] route<br/>index.tsx"]
    
    IndexRoute --> CustomNavbar
    IndexRoute --> HeroSection
    IndexRoute --> FeaturesSection
    IndexRoute --> ComparisonSection
    IndexRoute --> UsageExamples
    IndexRoute --> ProductHighlights
    
    GlobalCSS["../styles/globals.css"]
    IndexRoute -.imports.-> GlobalCSS
    
    UIComponents["@/components/ui/*"]
    HeroSection -.uses.-> UIComponents
    FeaturesSection -.uses.-> UIComponents
    ComparisonSection -.uses.-> UIComponents
    UsageExamples -.uses.-> UIComponents
```

The components are not used in the documentation pages, which are rendered through Nextra's MDX system. The landing page serves as a marketing entry point before users navigate to the actual documentation via the navbar links.

Sources: [website/src/page/index.tsx:1-50]()

---

# Page: Navigation Components

# Navigation Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [translator/nextra-template/app/[lang]/layout.tsx](translator/nextra-template/app/[lang]/layout.tsx)
- [website/src/components/custom-navbar.tsx](website/src/components/custom-navbar.tsx)
- [website/src/components/language-dropdown.tsx](website/src/components/language-dropdown.tsx)

</details>



## Purpose and Scope

This document describes the navigation system components used in the Qwen Code documentation website. The navigation system provides a custom navbar with logo, documentation links, GitHub repository links with star counts, and multi-language switching capabilities. 

For information about the overall layout structure and how these components integrate with Nextra themes, see [Layout Components](#5.1). For details about the multi-language routing system, see [Language Routing and Detection](#4.1).

## Overview

The navigation system consists of two primary components:

| Component | File Path | Purpose |
|-----------|-----------|---------|
| `CustomNavbar` | [website/src/components/custom-navbar.tsx]() | Main navigation bar with logo, links, and GitHub integration |
| `LanguageDropdown` | [website/src/components/language-dropdown.tsx]() | Multi-language selector dropdown |

These components work together to provide a responsive, feature-rich navigation experience across all documentation pages.

Sources: [website/src/components/custom-navbar.tsx:1-288](), [website/src/components/language-dropdown.tsx:1-138]()

## CustomNavbar Component

### Component Architecture

```mermaid
graph TB
    subgraph "CustomNavbar Component"
        CNRoot["CustomNavbar<br/>(custom-navbar.tsx:100-249)"]
        Props["NavbarProps Interface<br/>(custom-navbar.tsx:12-22)"]
        
        subgraph "Navigation Elements"
            Logo["Logo Element<br/>(custom-navbar.tsx:142-155)"]
            DocLink["Documentation Link<br/>(custom-navbar.tsx:196-223)"]
            ProjectLink["GitHub Project Link<br/>(custom-navbar.tsx:226-241)"]
            Children["Custom Children<br/>(custom-navbar.tsx:243-244)"]
        end
        
        subgraph "Supporting Components"
            Anchor["Anchor Component<br/>(custom-navbar.tsx:259-287)"]
        end
        
        subgraph "Hooks"
            UseStars["useGitHubStars Hook<br/>(custom-navbar.tsx:31-70)"]
            UseEffect["useEffect for API fetch<br/>(custom-navbar.tsx:35-67)"]
        end
        
        subgraph "Helper Functions"
            GetUserLang["getUserLanguage Function<br/>(custom-navbar.tsx:73-97)"]
            GetDocLink["getDocumentLink Function<br/>(custom-navbar.tsx:173-176)"]
        end
    end
    
    CNRoot --> Props
    CNRoot --> Logo
    CNRoot --> DocLink
    CNRoot --> ProjectLink
    CNRoot --> Children
    CNRoot --> UseStars
    
    UseStars --> UseEffect
    DocLink --> GetDocLink
    GetDocLink --> GetUserLang
    ProjectLink --> UseStars
    
    Logo -.->|"Uses NextLink"| Anchor
    DocLink -.->|"Uses NextLink"| Anchor
```

**Diagram: CustomNavbar Component Structure**

The `CustomNavbar` component provides a sticky navigation bar that mimics the Nextra theme styling while adding custom functionality. It accepts configuration through the `NavbarProps` interface and renders a responsive navigation bar with logo, documentation links, and external project links.

Sources: [website/src/components/custom-navbar.tsx:12-22](), [website/src/components/custom-navbar.tsx:100-249]()

### Navigation Props Interface

The component accepts the following props defined in [website/src/components/custom-navbar.tsx:12-22]():

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `logo` | `React.ReactNode` | - | Custom logo element |
| `logoLink` | `boolean \| string` | `true` | Logo link destination (home if true) |
| `projectLink` | `string` | - | GitHub repository URL |
| `projectIcon` | `React.ReactNode` | `GitHubIcon` | Icon for project link |
| `chatLink` | `string` | - | Discord/chat link URL |
| `chatIcon` | `React.ReactNode` | `DiscordIcon` | Icon for chat link |
| `className` | `string` | - | Additional CSS classes |
| `align` | `"left" \| "right"` | `"right"` | Navigation alignment |
| `children` | `React.ReactNode` | - | Additional navigation items |

Sources: [website/src/components/custom-navbar.tsx:12-22]()

### Styling Implementation

The navbar uses a layered styling approach that replicates Nextra's navigation aesthetics:

```mermaid
graph LR
    subgraph "Navbar Layers"
        Header["header.nextra-navbar<br/>(custom-navbar.tsx:117-120)"]
        BlurLayer["div.nextra-navbar-blur<br/>(custom-navbar.tsx:123-128)"]
        NavContainer["nav element<br/>(custom-navbar.tsx:131-136)"]
        Content["Navigation Content"]
    end
    
    Header --> BlurLayer
    Header --> NavContainer
    NavContainer --> Content
    
    subgraph "Key CSS Classes"
        Sticky["sticky top-0 z-30"]
        Backdrop["backdrop-blur-md bg-nextra-bg/70"]
        Border["nextra-border border-b"]
        MaxWidth["max-w-[var(--nextra-content-width)]"]
    end
    
    Header --> Sticky
    BlurLayer --> Backdrop
    BlurLayer --> Border
    NavContainer --> MaxWidth
```

**Diagram: Navbar Layering and Styling**

The navbar implements three distinct layers:
1. **Header container** [custom-navbar.tsx:183-248]() - Sticky positioned wrapper with z-index of 30
2. **Blur layer** [custom-navbar.tsx:185]() - Backdrop blur effect with semi-transparent background
3. **Navigation container** [custom-navbar.tsx:188-246]() - Content wrapper with max-width and padding

Sources: [website/src/components/custom-navbar.tsx:117-136](), [website/src/components/custom-navbar.tsx:183-248]()

### GitHub Stars Integration

The `useGitHubStars` hook fetches and displays repository star counts from the GitHub API:

```mermaid
sequenceDiagram
    participant Component as CustomNavbar
    participant Hook as useGitHubStars
    participant Parser as getRepoInfo
    participant API as GitHub API
    participant State as React State
    
    Component->>Hook: Pass projectLink URL
    Hook->>Parser: Extract owner/repo from URL
    Parser-->>Hook: Return {owner, repo}
    Hook->>API: GET /repos/{owner}/{repo}
    API-->>Hook: Return repository data
    Hook->>State: setStars(stargazers_count)
    State-->>Component: Render stars count
```

**Diagram: GitHub Stars Fetching Flow**

The implementation details:
- **Hook definition**: [custom-navbar.tsx:31-70]()
- **URL parsing**: Regex pattern `/github\.com\/([^\/]+)\/([^\/]+)/` extracts owner and repository name [custom-navbar.tsx:39-44]()
- **API endpoint**: `https://api.github.com/repos/${owner}/${repo}` [custom-navbar.tsx:52-54]()
- **State management**: `useState` for `stars` and `loading` state [custom-navbar.tsx:32-33]()
- **Error handling**: Console error logging on fetch failure [custom-navbar.tsx:60]()

The star count is displayed conditionally when `stars !== null` [custom-navbar.tsx:235-239](), showing a formatted number using `toLocaleString()`.

Sources: [website/src/components/custom-navbar.tsx:31-70](), [website/src/components/custom-navbar.tsx:235-239]()

### Language Detection

The `getUserLanguage` function determines the current language for navigation links:

```mermaid
flowchart TD
    Start["getUserLanguage Called"]
    CheckWindow{"typeof window<br/>!== 'undefined'?"}
    ParsePath["Parse pathname segments"]
    CheckPath{"First segment in<br/>supported languages?"}
    ExtractLang["Return path language"]
    CheckBrowser["Check navigator.language"]
    MatchBrowser{"Browser language<br/>matches supported?"}
    ReturnBrowser["Return matched language"]
    ReturnDefault["Return 'en'"]
    
    Start --> CheckWindow
    CheckWindow -->|No| ReturnDefault
    CheckWindow -->|Yes| ParsePath
    ParsePath --> CheckPath
    CheckPath -->|Yes| ExtractLang
    CheckPath -->|No| CheckBrowser
    CheckBrowser --> MatchBrowser
    MatchBrowser -->|Yes| ReturnBrowser
    MatchBrowser -->|No| ReturnDefault
```

**Diagram: Language Detection Logic**

The function implements a three-tier detection strategy [custom-navbar.tsx:73-97]():

1. **URL-based detection**: Checks if first path segment matches supported languages (`en`, `zh`, `de`, `fr`, `ru`, `ja`) [custom-navbar.tsx:76-86]()
2. **Browser language fallback**: Uses `navigator.language` if URL doesn't contain language [custom-navbar.tsx:89-94]()
3. **Default**: Returns `"en"` if no match found [custom-navbar.tsx:96]()

This language is used to construct documentation links via `getDocumentLink()` [custom-navbar.tsx:173-176](), which returns `/${userLang}` as the base documentation path.

Sources: [website/src/components/custom-navbar.tsx:73-97](), [website/src/components/custom-navbar.tsx:173-176]()

### Responsive Navigation

The navbar adapts its layout for mobile and desktop screens:

| Screen Size | Mobile (`max-md`) | Desktop (`md:`) |
|-------------|-------------------|-----------------|
| **Logo Alignment** | Controlled by `logoAlignClass` | Always `me-auto` |
| **Document Link** | Icon only (`BookOpen`) [custom-navbar.tsx:196-206]() | Icon + "Documentation" text [custom-navbar.tsx:216-223]() |
| **Right Section** | Hidden (`max-md:hidden`) | Visible with horizontal scroll [custom-navbar.tsx:209-245]() |
| **Mobile Specific** | Icon-only document link always visible | - |

The mobile document link [custom-navbar.tsx:196-206]() displays only a `BookOpen` icon with height 20, while the desktop version [custom-navbar.tsx:216-223]() shows the full text with icon height 24 and margin.

Sources: [website/src/components/custom-navbar.tsx:113-114](), [website/src/components/custom-navbar.tsx:196-223]()

### Anchor Component

The `Anchor` component [custom-navbar.tsx:259-287]() provides unified link handling for internal and external URLs:

```mermaid
flowchart LR
    AnchorComp["Anchor Component"]
    CheckExt{"href starts with<br/>'http' or '//'?"}
    ExternalLink["<a> tag with<br/>target='_blank'<br/>rel='noopener noreferrer'"]
    InternalLink["NextLink component<br/>for client-side routing"]
    
    AnchorComp --> CheckExt
    CheckExt -->|Yes| ExternalLink
    CheckExt -->|No| InternalLink
```

**Diagram: Anchor Component Link Type Routing**

The component detects external links via simple string matching [custom-navbar.tsx:266]() and applies appropriate security attributes (`target="_blank"`, `rel="noopener noreferrer"`) for external links [custom-navbar.tsx:269-279](), while using Next.js's `NextLink` for internal navigation [custom-navbar.tsx:282-286]().

Sources: [website/src/components/custom-navbar.tsx:259-287]()

## LanguageDropdown Component

### Component Structure

The `LanguageDropdown` component provides a dropdown menu for switching between 6 supported languages:

```mermaid
graph TB
    subgraph "LanguageDropdown Component"
        LDRoot["LanguageDropdown<br/>(language-dropdown.tsx:21-137)"]
        LDProps["LanguageDropdownProps<br/>(language-dropdown.tsx:17-19)"]
        
        subgraph "State Management"
            IsOpen["isOpen State<br/>(language-dropdown.tsx:24)"]
            IsMounted["isMounted State<br/>(language-dropdown.tsx:25)"]
            DropdownRef["dropdownRef Ref<br/>(language-dropdown.tsx:26)"]
        end
        
        subgraph "Navigation Hooks"
            Router["useRouter Hook<br/>(language-dropdown.tsx:27)"]
            Pathname["usePathname Hook<br/>(language-dropdown.tsx:28)"]
        end
        
        subgraph "Event Handlers"
            HandleChange["handleLanguageChange<br/>(language-dropdown.tsx:59-79)"]
            HandleOutside["handleClickOutside<br/>(language-dropdown.tsx:37-44)"]
        end
        
        subgraph "Render"
            Button["Trigger Button<br/>(language-dropdown.tsx:94-107)"]
            Menu["Dropdown Menu<br/>(language-dropdown.tsx:110-134)"]
        end
    end
    
    subgraph "Language Config"
        LangArray["languages Array<br/>(language-dropdown.tsx:8-15)"]
        LangItem1["en: English 🇺🇸"]
        LangItem2["zh: 中文 🇨🇳"]
        LangItem3["de: Deutsch 🇩🇪"]
        LangItem4["fr: Français 🇫🇷"]
        LangItem5["ru: Русский 🇷🇺"]
        LangItem6["ja: 日本語 🇯🇵"]
    end
    
    LDRoot --> LDProps
    LDRoot --> IsOpen
    LDRoot --> IsMounted
    LDRoot --> DropdownRef
    LDRoot --> Router
    LDRoot --> Pathname
    LDRoot --> HandleChange
    LDRoot --> HandleOutside
    LDRoot --> Button
    LDRoot --> Menu
    
    LangArray --> LangItem1
    LangArray --> LangItem2
    LangArray --> LangItem3
    LangArray --> LangItem4
    LangArray --> LangItem5
    LangArray --> LangItem6
    
    Menu --> LangArray
```

**Diagram: LanguageDropdown Component Architecture**

Sources: [website/src/components/language-dropdown.tsx:8-137]()

### Language Configuration

The component defines 6 supported languages with their display names and flag emojis [language-dropdown.tsx:8-15]():

| Locale Code | Display Name | Flag Emoji |
|-------------|--------------|------------|
| `en` | English | 🇺🇸 |
| `zh` | 中文 | 🇨🇳 |
| `de` | Deutsch | 🇩🇪 |
| `fr` | Français | 🇫🇷 |
| `ru` | Русский | 🇷🇺 |
| `ja` | 日本語 | 🇯🇵 |

Sources: [website/src/components/language-dropdown.tsx:8-15]()

### Hydration and Client-Side Rendering

The component implements careful hydration handling to avoid server-client mismatches:

```mermaid
stateDiagram-v2
    [*] --> ServerRender: Initial Render
    ServerRender --> ClientMount: Component Mounts
    ClientMount --> SetMounted: useEffect Runs
    SetMounted --> FullInteractive: isMounted = true
    
    ServerRender --> SimpleVersion: Render on Server
    SimpleVersion --> [*]: Static HTML
    
    FullInteractive --> InteractiveDropdown: User Can Interact
    InteractiveDropdown --> [*]: Full Features
```

**Diagram: Hydration State Management**

The implementation uses three key mechanisms:

1. **Mount tracking**: `isMounted` state set in `useEffect` [language-dropdown.tsx:31-33]()
2. **Server render fallback**: Returns simplified static version when `!isMounted` [language-dropdown.tsx:82-89]()
3. **Client-side guard**: Checks `isMounted` before navigation [language-dropdown.tsx:60]()

This prevents hydration errors and ensures proper client-side navigation functionality.

Sources: [website/src/components/language-dropdown.tsx:25](), [website/src/components/language-dropdown.tsx:31-33](), [website/src/components/language-dropdown.tsx:60](), [website/src/components/language-dropdown.tsx:82-89]()

### Language Switching Logic

The `handleLanguageChange` function reconstructs URLs with the new language code:

```mermaid
flowchart TD
    Start["handleLanguageChange(newLang)"]
    CheckMounted{"isMounted?"}
    SplitPath["Split pathname into segments"]
    CheckFirst{"First segment is<br/>language code?"}
    Replace["pathSegments[0] = newLang"]
    Prepend["pathSegments.unshift(newLang)"]
    Join["newPath = '/' + segments.join('/')"]
    Navigate["router.push(newPath)"]
    Close["setIsOpen(false)"]
    End["End"]
    
    Start --> CheckMounted
    CheckMounted -->|No| End
    CheckMounted -->|Yes| SplitPath
    SplitPath --> CheckFirst
    CheckFirst -->|Yes| Replace
    CheckFirst -->|No| Prepend
    Replace --> Join
    Prepend --> Join
    Join --> Navigate
    Navigate --> Close
    Close --> End
```

**Diagram: Language Switching Flow**

The switching logic [language-dropdown.tsx:59-79]():

1. **Extract path segments**: Splits pathname by `/` and filters empty strings [language-dropdown.tsx:63]()
2. **Detect current language**: Checks if first segment matches any language code [language-dropdown.tsx:66-68]()
3. **Replace or prepend**: Either replaces existing language code [language-dropdown.tsx:70]() or prepends new one [language-dropdown.tsx:73]()
4. **Navigate**: Uses Next.js `router.push()` to navigate [language-dropdown.tsx:77]()
5. **Close dropdown**: Sets `isOpen` to false [language-dropdown.tsx:78]()

Sources: [website/src/components/language-dropdown.tsx:59-79]()

### Click Outside Detection

The component implements click-outside behavior to close the dropdown:

```mermaid
sequenceDiagram
    participant User
    participant Dropdown
    participant Document
    participant Handler
    
    User->>Dropdown: Click button
    Dropdown->>Dropdown: setIsOpen(true)
    Dropdown->>Document: addEventListener('mousedown')
    
    User->>Document: Click outside
    Document->>Handler: Fire mousedown event
    Handler->>Dropdown: Check if target in dropdownRef
    Dropdown->>Dropdown: setIsOpen(false)
    Dropdown->>Document: removeEventListener('mousedown')
```

**Diagram: Click Outside Detection Flow**

The implementation [language-dropdown.tsx:36-53]():

1. **Event listener attachment**: Adds `mousedown` listener when dropdown opens [language-dropdown.tsx:47]()
2. **Reference checking**: Uses `dropdownRef.current.contains()` to detect clicks outside [language-dropdown.tsx:38-42]()
3. **Cleanup**: Removes event listener on unmount or when dropdown closes [language-dropdown.tsx:50-52]()

The `dropdownRef` is created using `useRef<HTMLDivElement>(null)` [language-dropdown.tsx:26]() and attached to the container div [language-dropdown.tsx:92]().

Sources: [website/src/components/language-dropdown.tsx:26](), [website/src/components/language-dropdown.tsx:36-53](), [language-dropdown.tsx:92]()

### Visual States

The dropdown menu applies different styles based on active state:

| State | CSS Classes | Indicators |
|-------|-------------|------------|
| **Active language** | `bg-blue-50 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300` | Checkmark (✓) |
| **Hover** | `hover:bg-gray-50 dark:hover:bg-gray-700` | - |
| **Default** | `text-gray-700 dark:text-gray-200` | - |

The active language displays a checkmark in the right margin [language-dropdown.tsx:125-129]() and uses blue background colors [language-dropdown.tsx:119]().

Sources: [website/src/components/language-dropdown.tsx:113-131]()

## Navigation Integration

### Layout Integration

The navigation components integrate into the language-specific layout through the Nextra theme system:

```mermaid
graph TB
    subgraph "App Router Structure"
        LangLayout["LanguageLayout<br/>(app/[lang]/layout.tsx:29-67)"]
        ParamsLang["params.lang<br/>(app/[lang]/layout.tsx:30)"]
        PageMap["getPageMap(/${lang})<br/>(app/[lang]/layout.tsx:33)"]
    end
    
    subgraph "Nextra Components"
        NextraNavbar["Nextra Navbar Component<br/>(app/[lang]/layout.tsx:36-48)"]
        NextraLayout["Nextra Layout Component<br/>(app/[lang]/layout.tsx:51-66)"]
    end
    
    subgraph "Custom Navigation"
        Logo["Logo Element<br/>(app/[lang]/layout.tsx:38-42)"]
        ProjectLink["projectLink prop<br/>(app/[lang]/layout.tsx:44)"]
        LangDropdown["LanguageDropdown<br/>(app/[lang]/layout.tsx:46)"]
    end
    
    subgraph "i18n Configuration"
        I18nMaps["i18n_maps Array<br/>(app/[lang]/layout.tsx:9-16)"]
        FilteredI18n["Filtered i18n Array<br/>(app/[lang]/layout.tsx:18-20)"]
    end
    
    LangLayout --> ParamsLang
    LangLayout --> PageMap
    LangLayout --> NextraNavbar
    LangLayout --> NextraLayout
    
    NextraNavbar --> Logo
    NextraNavbar --> ProjectLink
    NextraNavbar --> LangDropdown
    
    I18nMaps --> FilteredI18n
    FilteredI18n --> NextraLayout
    PageMap --> NextraLayout
    NextraNavbar --> NextraLayout
    
    LangDropdown -.->|"Receives"| ParamsLang
```

**Diagram: Navigation Integration in Layout**

The navigation is integrated through the `Navbar` component from `nextra-theme-docs` [app/[lang]/layout.tsx:36](), which accepts:

- **Logo**: Custom React element with site title [app/[lang]/layout.tsx:38-42]()
- **projectLink**: GitHub repository URL [app/[lang]/layout.tsx:44]()
- **Children**: `LanguageDropdown` component with current language [app/[lang]/layout.tsx:46]()

The `Navbar` is then passed to the `Layout` component [app/[lang]/layout.tsx:51-66]() along with other configuration like `pageMap`, `i18n`, and sidebar settings.

Sources: [translator/nextra-template/app/[lang]/layout.tsx:29-67](), [translator/nextra-template/app/[lang]/layout.tsx:9-20]()

### I18n Configuration Flow

```mermaid
flowchart LR
    I18nMaps["i18n_maps<br/>Full Language List<br/>(app/[lang]/layout.tsx:9-16)"]
    Locales["locales Array<br/>from asset-prefix.mjs<br/>(app/[lang]/layout.tsx:8)"]
    Filter["Filter Operation<br/>(app/[lang]/layout.tsx:18-20)"]
    I18n["i18n Array<br/>Active Languages"]
    NextraLayout["Nextra Layout<br/>i18n prop<br/>(app/[lang]/layout.tsx:56)"]
    
    I18nMaps --> Filter
    Locales --> Filter
    Filter --> I18n
    I18n --> NextraLayout
```

**Diagram: i18n Configuration Processing**

The language configuration flows through these steps:

1. **Define full list**: `i18n_maps` array contains all 6 languages with locale and name [app/[lang]/layout.tsx:9-16]()
2. **Import active locales**: `locales` array from `asset-prefix.mjs` defines enabled languages [app/[lang]/layout.tsx:8]()
3. **Filter**: Only include languages present in `locales` array [app/[lang]/layout.tsx:18-20]()
4. **Pass to Layout**: Filtered `i18n` array passed to Nextra `Layout` component [app/[lang]/layout.tsx:56]()

This allows the build system to control which languages are active through the `asset-prefix.mjs` configuration.

Sources: [translator/nextra-template/app/[lang]/layout.tsx:8-20](), [translator/nextra-template/app/[lang]/layout.tsx:56]()

### Static Route Generation

The layout generates static routes for all supported languages:

```mermaid
flowchart TD
    GenFunc["generateStaticParams<br/>(app/[lang]/layout.tsx:69)"]
    Locales["locales Array"]
    MapOp["Map Operation"]
    Route1["{ lang: 'en' }"]
    Route2["{ lang: 'zh' }"]
    Route3["{ lang: 'de' }"]
    Route4["{ lang: 'fr' }"]
    Route5["{ lang: 'ru' }"]
    Route6["{ lang: 'ja' }"]
    
    GenFunc --> Locales
    Locales --> MapOp
    MapOp --> Route1
    MapOp --> Route2
    MapOp --> Route3
    MapOp --> Route4
    MapOp --> Route5
    MapOp --> Route6
```

**Diagram: Static Parameter Generation**

The `generateStaticParams` function [app/[lang]/layout.tsx:69-75]() maps the `locales` array to create parameter objects for Next.js static generation. This ensures all language routes are pre-rendered during the build process.

Sources: [translator/nextra-template/app/[lang]/layout.tsx:69-75]()

## Responsive Navigation Behavior

### Breakpoint Strategy

The navigation implements a mobile-first responsive design with the following breakpoints:

| Feature | Mobile (< 768px) | Desktop (≥ 768px) |
|---------|------------------|-------------------|
| **Logo alignment** | Controlled by `align` prop | Always auto-margin-end |
| **Document link** | Icon-only, always visible | Icon + text label |
| **Navigation items** | Hidden | Visible with scroll |
| **Stars display** | Hidden with parent | Visible next to GitHub icon |
| **Dropdown position** | Right-aligned | Right-aligned |

The `md:` prefix indicates Tailwind's medium breakpoint at 768px. Elements with `max-md:` classes apply only below this threshold.

Sources: [website/src/components/custom-navbar.tsx:113-114](), [website/src/components/custom-navbar.tsx:196-223]()

### Mobile Navigation Layout

On mobile devices, the navigation simplifies to essential elements:

```mermaid
graph LR
    subgraph "Mobile Navigation (< 768px)"
        MLogo["Logo<br/>(Left)"]
        MDoc["BookOpen Icon<br/>(Center-Right)"]
        MEmpty["Empty Space<br/>(Right)"]
    end
    
    MLogo -.->|"max-md:me-auto or max-md:me-0"| MDoc
    MDoc -.->|"md:hidden"| MEmpty
```

**Diagram: Mobile Navigation Layout**

The mobile-specific document link [custom-navbar.tsx:196-206]():
- Uses `md:hidden` to hide on desktop
- Displays only `BookOpen` icon without text
- Positioned between logo and right edge

Sources: [website/src/components/custom-navbar.tsx:196-206]()

### Desktop Navigation Layout

Desktop navigation displays full feature set with horizontal scrolling:

```mermaid
graph LR
    subgraph "Desktop Navigation (≥ 768px)"
        DLogo["Logo<br/>(Left)"]
        DDoc["Documentation<br/>+ BookOpen Icon"]
        DGitHub["GitHub Icon<br/>+ Stars Count"]
        DChildren["Custom Children"]
        DLang["LanguageDropdown"]
    end
    
    DLogo -.->|"md:me-auto"| DDoc
    DDoc --> DGitHub
    DGitHub --> DChildren
    DChildren --> DLang
```

**Diagram: Desktop Navigation Layout**

The desktop navigation [custom-navbar.tsx:209-245]():
- Hidden with `max-md:hidden` on mobile
- Contains horizontal scrollbar via `overflow-x-auto nextra-scrollbar`
- Displays full text labels and icons
- Shows GitHub stars count when available

Sources: [website/src/components/custom-navbar.tsx:209-245]()

### Overflow Handling

The desktop navigation container [custom-navbar.tsx:211]() uses:
- `overflow-x-auto`: Enables horizontal scrolling when content exceeds width
- `nextra-scrollbar`: Custom scrollbar styling from Nextra theme
- `py-1.5`: Vertical padding to accommodate scrollbar

This allows flexible content width while maintaining visual consistency across viewport sizes.

Sources: [website/src/components/custom-navbar.tsx:209-214]()

---

# Page: MDX Components

# MDX Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/mdx-components.tsx](website/mdx-components.tsx)

</details>



This document covers the custom MDX component system used in the Qwen Code documentation website. It details the implementation of custom components that override or extend Nextra's default MDX rendering behavior, focusing on the environment-aware image path resolution system required for GitHub Pages deployment.

For information about how MDX content files are processed and rendered with metadata and TOC, see [MDX Content Rendering](#4.2). For details on the overall component library structure, see [Component Library](#5).

## Purpose and Scope

The MDX component system provides a mechanism to customize how MDX content is rendered in the documentation site. The primary customization in this codebase is the `CustomImg` component, which dynamically adjusts image paths based on the deployment environment to ensure correct asset loading in both development and production (GitHub Pages with base path `/qwen-code-docs`).

## System Architecture

The MDX component system follows a composition pattern where default Nextra theme components are imported, extended with custom implementations, and then exported for use throughout the application.

```mermaid
graph TB
    subgraph "Nextra Theme System"
        NextraTheme["nextra-theme-docs"]
        GetDocsMDX["getDocsMDXComponents()"]
        DefaultComponents["Default MDX Components"]
    end
    
    subgraph "Custom Component Layer"
        MDXComponentsFile["mdx-components.tsx"]
        CustomImg["CustomImg Component"]
        UseMDXComponents["useMDXComponents()"]
    end
    
    subgraph "Composition Process"
        DocsComponents["docsComponents object"]
        MergeComponents["Component Merging"]
        FinalComponents["Final Component Map"]
    end
    
    subgraph "MDX Rendering"
        MDXContent["MDX Content Files"]
        MDXCompiler["MDX Compiler"]
        RenderedPage["Rendered Page"]
    end
    
    NextraTheme --> GetDocsMDX
    GetDocsMDX --> DefaultComponents
    
    MDXComponentsFile --> CustomImg
    MDXComponentsFile --> UseMDXComponents
    
    DefaultComponents --> DocsComponents
    DocsComponents --> MergeComponents
    CustomImg --> MergeComponents
    MergeComponents --> FinalComponents
    UseMDXComponents --> FinalComponents
    
    MDXContent --> MDXCompiler
    FinalComponents --> MDXCompiler
    MDXCompiler --> RenderedPage
    
    style CustomImg fill:#8b5cf6,color:#fff
    style UseMDXComponents fill:#7c3aed,color:#fff
```

**Sources**: [website/mdx-components.tsx:1-28]()

## Component Implementation

### useMDXComponents Function

The `useMDXComponents` function is the main export that Next.js and Nextra use to retrieve custom MDX component mappings. It follows the `UseMDXComponents` type signature from `nextra/mdx-components`.

The function signature is:

```typescript
export const useMDXComponents: UseMDXComponents<any> = (components = {}) => ({
  ...docsComponents,
  img: CustomImg,
  ...components,
});
```

This implementation:

| Step | Action | Purpose |
|------|--------|---------|
| 1 | Spread `docsComponents` | Include all default Nextra theme components |
| 2 | Override `img` | Replace default image renderer with `CustomImg` |
| 3 | Spread `components` | Allow caller to override any component |

The spread order ensures that custom components take precedence: `docsComponents` provides the base, `img: CustomImg` overrides the image component, and the final `components` spread allows for runtime overrides.

**Sources**: [website/mdx-components.tsx:23-27]()

### Default Components Integration

The system imports default components from Nextra theme and enhances them with icons:

```typescript
const docsComponents = getDocsMDXComponents({
  pre: withIcons(Pre, { js: GitHubIcon }),
});
```

This configuration:
- Calls `getDocsMDXComponents` from `nextra-theme-docs` to get all default rendering components
- Enhances the `<pre>` code block component with icon support via `withIcons`
- Associates JavaScript code blocks with the `GitHubIcon`

The `withIcons` wrapper from `nextra/components` adds visual indicators to code blocks based on language or file type.

**Sources**: [website/mdx-components.tsx:2-4, 19-21]()

## CustomImg Component

### Path Resolution System

The `CustomImg` component solves a critical deployment issue: GitHub Pages serves the site from a subdirectory (`/qwen-code-docs`), but MDX files reference images using relative paths (`../assets/image.png`). Without path adjustment, these images would fail to load in production.

```mermaid
graph LR
    subgraph "Development Environment"
        DevMDX["MDX: ../assets/logo.png"]
        DevEnv["NODE_ENV !== 'production'"]
        DevPrefix["assetPrefix = ''"]
        DevPath["/assets/logo.png"]
    end
    
    subgraph "Production Environment"
        ProdMDX["MDX: ../assets/logo.png"]
        ProdEnv["NODE_ENV === 'production'"]
        ProdPrefix["assetPrefix = '/qwen-code-docs'"]
        ProdPath["/qwen-code-docs/assets/logo.png"]
    end
    
    subgraph "CustomImg Component"
        PropsInput["props.src"]
        EnvCheck["Check NODE_ENV"]
        PathReplace["Replace ../assets/ with prefix"]
        ImgRender["<img src={adjustedSrc} />"]
    end
    
    DevMDX --> PropsInput
    ProdMDX --> PropsInput
    
    PropsInput --> EnvCheck
    EnvCheck -->|dev| DevEnv
    EnvCheck -->|prod| ProdEnv
    
    DevEnv --> DevPrefix
    ProdEnv --> ProdPrefix
    
    DevPrefix --> PathReplace
    ProdPrefix --> PathReplace
    
    PathReplace -->|dev| DevPath
    PathReplace -->|prod| ProdPath
    
    DevPath --> ImgRender
    ProdPath --> ImgRender
    
    style CustomImg fill:#8b5cf6,color:#fff
    style EnvCheck fill:#7c3aed,color:#fff
```

**Sources**: [website/mdx-components.tsx:8-17]()

### Implementation Details

The `CustomImg` component implementation:

```typescript
const CustomImg = (props: ImgHTMLAttributes<HTMLImageElement>) => {
  const { src, ...rest } = props;
  // 根据环境设置资源前缀
  const isProduction = process.env.NODE_ENV === "production";
  const assetPrefix = isProduction ? "/qwen-code-docs" : "";
  // 将 ../assets/ 替换为带前缀的 /assets/
  const adjustedSrc = src?.replace(/\.\.\/assets\//, `${assetPrefix}/assets/`);
  return <img src={adjustedSrc} {...rest} />;
};
```

The component accepts standard HTML image attributes via `ImgHTMLAttributes<HTMLImageElement>` and processes them as follows:

| Line | Operation | Description |
|------|-----------|-------------|
| 10 | `const { src, ...rest } = props` | Destructure `src` for processing, preserve other attributes |
| 12 | `process.env.NODE_ENV === "production"` | Environment detection |
| 13 | `assetPrefix = isProduction ? "/qwen-code-docs" : ""` | Set base path for GitHub Pages |
| 15 | `src?.replace(/\.\.\/assets\//, ...)` | Transform relative paths to absolute paths |
| 16 | `<img src={adjustedSrc} {...rest} />` | Render standard `<img>` element |

The regex pattern `/\.\.\/assets\//` specifically targets the relative path pattern used in MDX content files. The optional chaining `src?.replace` prevents errors if `src` is undefined.

**Sources**: [website/mdx-components.tsx:9-17]()

### Path Transformation Examples

The path transformation behavior varies by environment:

| Original MDX Path | Development Output | Production Output |
|-------------------|-------------------|-------------------|
| `../assets/logo.png` | `/assets/logo.png` | `/qwen-code-docs/assets/logo.png` |
| `../assets/images/screenshot.png` | `/assets/images/screenshot.png` | `/qwen-code-docs/assets/images/screenshot.png` |
| `https://example.com/image.png` | `https://example.com/image.png` | `https://example.com/image.png` |
| `/static/image.png` | `/static/image.png` | `/static/image.png` |

External URLs and absolute paths that don't match the `../assets/` pattern are left unchanged, ensuring flexibility for different image sources.

## Integration with Rendering Pipeline

The MDX component system integrates with the broader content rendering pipeline:

```mermaid
graph TD
    subgraph "Content Layer"
        MDXFile["MDX Documentation File"]
        ImageRef["Image Reference: ../assets/logo.png"]
    end
    
    subgraph "Routing Layer"
        DynamicRoute["[lang]/[[...mdxPath]]/page.tsx"]
        ImportPage["importPage() function"]
    end
    
    subgraph "MDX Processing"
        NextraMDX["Nextra MDX Compiler"]
        ComponentLookup["Component Lookup"]
        UseMDXComponents["useMDXComponents()"]
    end
    
    subgraph "Component Resolution"
        DocsComponents["Default Nextra Components"]
        CustomImg["CustomImg Component"]
        ComponentMap["Final Component Map"]
    end
    
    subgraph "Rendering"
        MDXContentComponent["MDXContent Component"]
        WrapperComponent["Wrapper Component"]
        RenderedOutput["HTML Output"]
    end
    
    MDXFile --> ImageRef
    MDXFile --> DynamicRoute
    DynamicRoute --> ImportPage
    
    ImportPage --> NextraMDX
    NextraMDX --> ComponentLookup
    ComponentLookup --> UseMDXComponents
    
    UseMDXComponents --> DocsComponents
    UseMDXComponents --> CustomImg
    DocsComponents --> ComponentMap
    CustomImg --> ComponentMap
    
    ComponentMap --> MDXContentComponent
    ImageRef --> CustomImg
    MDXContentComponent --> WrapperComponent
    WrapperComponent --> RenderedOutput
    
    style UseMDXComponents fill:#8b5cf6,color:#fff
    style CustomImg fill:#7c3aed,color:#fff
```

**Sources**: [website/mdx-components.tsx:1-28]()

## Type Safety

The implementation uses TypeScript types from multiple sources:

| Import | Type/Function | Purpose |
|--------|---------------|---------|
| `nextra/mdx-components` | `UseMDXComponents` | Type for the main export function |
| `nextra-theme-docs` | `useMDXComponents` (as `getDocsMDXComponents`) | Factory for default components |
| `nextra/components` | `Pre`, `withIcons` | Code block components with icon support |
| `nextra/icons` | `GitHubIcon` | Icon component for code blocks |
| `react` | `ImgHTMLAttributes` | Type for image props |

The `UseMDXComponents<any>` generic type allows the component map to accept any additional custom components while maintaining type safety for the core MDX elements.

**Sources**: [website/mdx-components.tsx:1-6]()

## Environment Variables

The component relies on the `NODE_ENV` environment variable for path resolution:

| Environment | `NODE_ENV` Value | Asset Prefix | Typical Use Case |
|-------------|-----------------|--------------|------------------|
| Development | `"development"` | `""` (empty) | Local `npm run dev` |
| Production | `"production"` | `"/qwen-code-docs"` | GitHub Pages deployment |

This environment variable is automatically set by Next.js during build and runtime. The production value corresponds to the `basePath` and `assetPrefix` configuration in `next.config.mjs` (see [Configuration Files](#6.1)).

**Sources**: [website/mdx-components.tsx:12-13]()

## Extensibility

The component system is designed for extensibility. New custom components can be added by:

1. Defining the component in `mdx-components.tsx`
2. Adding it to the object returned by `useMDXComponents`
3. Ensuring proper TypeScript types

For example, to add a custom callout component:

```typescript
const CustomCallout = ({ type, children }) => {
  // Implementation
};

export const useMDXComponents: UseMDXComponents<any> = (components = {}) => ({
  ...docsComponents,
  img: CustomImg,
  Callout: CustomCallout, // Add custom component
  ...components,
});
```

The spread operator pattern ensures that components can be overridden at multiple levels: defaults from Nextra, custom implementations in this file, and runtime overrides from the caller.

**Sources**: [website/mdx-components.tsx:23-27]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [translator/nextra-template/next.config.mjs](translator/nextra-template/next.config.mjs)
- [translator/nextra-template/tsconfig.json](translator/nextra-template/tsconfig.json)
- [website/.gitignore](website/.gitignore)
- [website/next.config.mjs](website/next.config.mjs)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/tsconfig.json](website/tsconfig.json)

</details>



This document covers the complete build pipeline, configuration files, dependency management, and automated deployment system for the Qwen Code documentation website. It explains how the source code is compiled, bundled into a static site, and deployed to GitHub Pages.

For information about the overall system architecture and how these components fit together, see [Architecture Overview](#2). For details on content organization and MDX rendering, see [Multi-Language Content System](#4).

## Overview

The build and deployment system consists of:

- **Next.js static export** configured via `next.config.mjs` for GitHub Pages deployment
- **TypeScript compilation** configured via `tsconfig.json`
- **Nextra integration** for MDX documentation processing
- **Pagefind search indexing** run post-build
- **GitHub Actions CI/CD** automating the entire deployment pipeline

```mermaid
graph TB
    subgraph "Source Code"
        TS["TypeScript/TSX Files<br/>src/**/*.ts(x)"]
        MDX["MDX Content<br/>content/**/*.md"]
        Config["Configuration<br/>next.config.mjs<br/>tsconfig.json<br/>package.json"]
    end
    
    subgraph "Build Commands"
        DevScript["npm run dev<br/>next dev"]
        BuildScript["npm run build<br/>next build"]
        PostBuildScript["npm run postbuild<br/>pagefind --site out"]
    end
    
    subgraph "Build Process"
        TSCompile["TypeScript Compilation<br/>tsc (noEmit=true)"]
        NextBuild["Next.js Build<br/>Static Generation<br/>output: export"]
        PagefindIndex["Pagefind CLI<br/>Search Index Generation"]
    end
    
    subgraph "Output Artifacts"
        OutDir["out/ directory<br/>Static HTML/CSS/JS"]
        PagefindDir["out/_pagefind/<br/>Search Index Files"]
    end
    
    DevScript --> NextBuild
    BuildScript --> NextBuild
    
    TS --> TSCompile
    MDX --> NextBuild
    Config --> NextBuild
    
    TSCompile -.->|"Type Checking"| NextBuild
    NextBuild --> OutDir
    
    PostBuildScript --> PagefindIndex
    OutDir --> PagefindIndex
    PagefindIndex --> PagefindDir
```

**Sources:** [website/package.json:1-67](), [website/next.config.mjs:1-32](), [website/tsconfig.json:1-28]()

## Configuration Files

### Next.js Configuration

The `next.config.mjs` file configures Next.js with Nextra integration and GitHub Pages-specific settings.

**Key Configuration Settings:**

| Setting | Value | Purpose |
|---------|-------|---------|
| `output` | `"export"` | Generates fully static HTML files |
| `basePath` | `/qwen-code-docs` (prod) | Base URL path for GitHub Pages |
| `assetPrefix` | `/qwen-code-docs` (prod) | Prefix for all asset URLs |
| `trailingSlash` | `true` | Ensures URLs end with `/` for static hosting |
| `images.unoptimized` | `true` | Disables Next.js image optimization (required for static export) |

```mermaid
graph LR
    subgraph "next.config.mjs Structure"
        Nextra["withNextra()<br/>nextra() wrapper"]
        NextraConfig["Nextra Config<br/>latex: true<br/>search.codeblocks: false<br/>contentDirBasePath: '/'<br/>unstable_shouldAddLocaleToLinks: true"]
        NextJSConfig["Next.js Config<br/>output: 'export'<br/>basePath: assetPrefix<br/>assetPrefix: assetPrefix<br/>trailingSlash: true"]
        I18NConfig["i18n Config<br/>locales: [en,zh,de,fr,ru,ja]<br/>defaultLocale: 'en'"]
        EnvCheck["Environment Check<br/>process.env.NODE_ENV === 'production'"]
    end
    
    EnvCheck -->|"Production"| AssetPrefix["assetPrefix = '/qwen-code-docs'"]
    EnvCheck -->|"Development"| AssetPrefixDev["assetPrefix = ''"]
    
    NextraConfig --> Nextra
    Nextra --> NextJSConfig
    I18NConfig --> NextJSConfig
    AssetPrefix --> NextJSConfig
    AssetPrefixDev --> NextJSConfig
```

**Sources:** [website/next.config.mjs:1-32]()

**Nextra Configuration Details:**

- `latex: true` - Enables LaTeX math rendering in MDX
- `search.codeblocks: false` - Excludes code blocks from search indexing
- `contentDirBasePath: "/"` - Sets base path for content resolution
- `unstable_shouldAddLocaleToLinks: true` - Adds locale prefix to internal links

**Sources:** [website/next.config.mjs:3-10]()

### TypeScript Configuration

The `tsconfig.json` file configures TypeScript compilation options for the project.

**Compiler Options:**

| Option | Value | Purpose |
|--------|-------|---------|
| `lib` | `["dom", "dom.iterable", "esnext"]` | Type definitions for browser and ESNext |
| `module` | `"esnext"` | Use ESNext module syntax |
| `moduleResolution` | `"bundler"` | Use bundler-style module resolution |
| `jsx` | `"preserve"` | Preserve JSX for Next.js to process |
| `noEmit` | `true` | No compiled output (Next.js handles bundling) |
| `strict` | `false` | Relaxed type checking |
| `incremental` | `true` | Faster recompilation |

**Path Aliases:**

```typescript
"paths": {
  "@/*": ["./src/*"]
}
```

This allows imports like `import { Component } from '@/components/Component'` instead of relative paths.

**Sources:** [website/tsconfig.json:1-28]()

## Dependencies and Build Scripts

### Runtime Dependencies

The project relies on several key dependency categories:

**Next.js and Nextra Stack:**

| Package | Version | Purpose |
|---------|---------|---------|
| `next` | `^14.0.0` | React framework for static site generation |
| `nextra` | `^4.3.0` | Documentation site generator |
| `nextra-theme-docs` | `^4.3.0` | Documentation theme for Nextra |

**UI Component Libraries:**

- **Radix UI** - 15 component packages (`@radix-ui/react-*`) for accessible UI primitives
- **lucide-react** (`^0.539.0`) - Icon library
- **next-themes** (`^0.4.6`) - Theme management
- **sonner** (`^2.0.5`) - Toast notifications

**Styling Dependencies:**

| Package | Version | Purpose |
|---------|---------|---------|
| `tailwindcss` | `^4.1.10` | Utility-first CSS framework |
| `@tailwindcss/postcss` | `^4.1.10` | PostCSS plugin for Tailwind |
| `tailwind-merge` | `^3.0.1` | Merge Tailwind classes |
| `tw-animate-css` | `^1.2.4` | Animation utilities |
| `autoprefixer` | `^10.4.21` | Add vendor prefixes |

**Utility Libraries:**

- `class-variance-authority` (`^0.7.0`) - Component variant styling
- `clsx` (`^2.0.0`) - Class name concatenation

**Sources:** [website/package.json:20-46]()

### Development Dependencies

**Build Tools:**

| Package | Version | Purpose |
|---------|---------|---------|
| `pagefind` | `^1.4.0` | Static search index generation |
| `typescript` | `^5.0.0` | TypeScript compiler |
| `tsup` | `^8.0.0` | TypeScript bundler |
| `tsx` | `^4.6.0` | TypeScript execution |

**Type Definitions:**

- `@types/node` (`24.3.0`)
- `@types/react` (`^18.0.0`)
- `@types/react-dom` (`^18.0.0`)

**Sources:** [website/package.json:48-62]()

### NPM Scripts

The `package.json` defines three main scripts:

```json
{
  "dev": "next dev",
  "build": "next build",
  "postbuild": "pagefind --site out --output-path out/_pagefind"
}
```

**Script Details:**

1. **`npm run dev`** - Starts development server at `http://localhost:3000`
   - Hot module replacement enabled
   - No asset prefix applied
   - Sources: [website/package.json:6]()

2. **`npm run build`** - Generates production static site
   - Runs `next build` with `output: "export"` configuration
   - Outputs to `out/` directory
   - Applies `/qwen-code-docs` asset prefix in production
   - Sources: [website/package.json:7]()

3. **`npm run postbuild`** - Automatically runs after build
   - Executes `pagefind --site out --output-path out/_pagefind`
   - Indexes all HTML files in `out/` directory
   - Generates search index at `out/_pagefind/`
   - Sources: [website/package.json:8]()

**Sources:** [website/package.json:5-9]()

## Build Process

### Static Site Generation Flow

```mermaid
graph TB
    subgraph "Input Phase"
        PackageJSON["package.json<br/>Dependencies & Scripts"]
        NextConfig["next.config.mjs<br/>Build Configuration"]
        TSConfig["tsconfig.json<br/>Type Checking"]
        ContentFiles["content/**/*.md<br/>MDX Documentation"]
        ComponentFiles["src/**/*.tsx<br/>React Components"]
    end
    
    subgraph "Compilation Phase"
        NPMInstall["npm install<br/>Install Dependencies"]
        TSCheck["Type Checking<br/>tsc --noEmit"]
        NextBuildStart["next build<br/>Start Build"]
    end
    
    subgraph "Next.js Build Phases"
        CompilePages["Compile Pages<br/>generateStaticParams()<br/>generateMetadata()"]
        RenderStatic["Static Rendering<br/>Pre-render all routes<br/>6 languages x N pages"]
        OptimizeAssets["Optimize Assets<br/>CSS/JS Bundling<br/>Asset Prefix Application"]
    end
    
    subgraph "Post-Build Phase"
        ExportComplete["Export Complete<br/>out/ directory"]
        PagefindStart["pagefind CLI<br/>--site out"]
        IndexGeneration["Generate Search Index<br/>Parse HTML content<br/>Extract searchable text"]
        SearchComplete["Search Index Complete<br/>out/_pagefind/"]
    end
    
    subgraph "Output Artifacts"
        HTMLFiles["HTML Files<br/>*.html with trailing slash"]
        CSSBundle["CSS Bundle<br/>Tailwind + Global Styles"]
        JSBundle["JS Bundle<br/>React Hydration Code"]
        SearchIndex["Search Index<br/>pagefind.js + index files"]
        StaticAssets["Static Assets<br/>Fonts, Images"]
    end
    
    PackageJSON --> NPMInstall
    NextConfig --> NextBuildStart
    TSConfig --> TSCheck
    
    NPMInstall --> NextBuildStart
    TSCheck -.->|"Validation"| NextBuildStart
    
    ContentFiles --> CompilePages
    ComponentFiles --> CompilePages
    
    NextBuildStart --> CompilePages
    CompilePages --> RenderStatic
    RenderStatic --> OptimizeAssets
    OptimizeAssets --> ExportComplete
    
    ExportComplete --> PagefindStart
    PagefindStart --> IndexGeneration
    IndexGeneration --> SearchComplete
    
    ExportComplete --> HTMLFiles
    ExportComplete --> CSSBundle
    ExportComplete --> JSBundle
    ExportComplete --> StaticAssets
    SearchComplete --> SearchIndex
```

**Sources:** [website/package.json:5-9](), [website/next.config.mjs:15-31](), [.github/workflows/deploy-docs.yml:29-31]()

### Next.js Static Export Configuration

The `output: "export"` configuration in `next.config.mjs` enables full static HTML generation:

**Static Generation Features:**

1. **Pre-rendering:** All pages are rendered at build time
   - Uses `generateStaticParams()` for dynamic routes
   - Generates SEO metadata via `generateMetadata()`
   - Sources: [website/next.config.mjs:26]()

2. **Asset Optimization:**
   - CSS bundling with Tailwind PostCSS
   - JavaScript bundling and code splitting
   - Font files copied to `out/_next/static/`
   - Sources: [website/next.config.mjs:28-30]()

3. **Trailing Slash Handling:**
   - `trailingSlash: true` creates `/path/index.html` files
   - Enables direct serving from static hosts
   - Sources: [website/next.config.mjs:27]()

**Environment-Specific Configuration:**

```javascript
const isProduction = process.env.NODE_ENV === "production";
const assetPrefix = isProduction ? "/qwen-code-docs" : "";
```

- **Development:** No asset prefix (local server at `/`)
- **Production:** `/qwen-code-docs` prefix for GitHub Pages
- Applied to both `basePath` and `assetPrefix` options

**Sources:** [website/next.config.mjs:12-18]()

### Pagefind Search Index Generation

The `postbuild` script runs Pagefind after Next.js build completes:

```bash
pagefind --site out --output-path out/_pagefind
```

**Pagefind Process:**

1. **Content Discovery:**
   - Scans all HTML files in `out/` directory
   - Identifies main content areas
   - Extracts searchable text

2. **Index Building:**
   - Creates full-text search index
   - Generates metadata for each page
   - Optimizes for fast client-side search

3. **Output Files:**
   - `pagefind.js` - Search library
   - `pagefind-ui.js` - UI components
   - `pagefind-ui.css` - Search UI styles
   - Fragment files for search results

**Excluded Content:**

- Code blocks excluded via Nextra config: `search: { codeblocks: false }`
- Navigation elements automatically filtered
- Ignored files: `_pagefind/` itself

**Sources:** [website/package.json:8](), [website/next.config.mjs:5-7](), [website/.gitignore:7-8]()

## CI/CD Pipeline

### GitHub Actions Workflow

The deployment is fully automated via GitHub Actions workflow defined in `.github/workflows/deploy-docs.yml`.

```mermaid
graph TB
    subgraph "Trigger"
        PushMain["Push to main branch<br/>on.push.branches: [main]"]
    end
    
    subgraph "GitHub Actions Job: build-and-deploy"
        Runner["runs-on: ubuntu-latest"]
        
        StepCheckout["Step: Checkout<br/>uses: actions/checkout@v4"]
        StepNode["Step: Install Node.js<br/>uses: actions/setup-node@v3<br/>node-version: 18"]
        StepInstall["Step: Install dependencies<br/>npm install<br/>working-directory: ./website"]
        StepBuild["Step: Build website<br/>npm run build<br/>working-directory: ./website"]
        StepDeploy["Step: Deploy to GitHub Pages<br/>uses: peaceiris/actions-gh-pages@v3<br/>publish_dir: ./website/out"]
    end
    
    subgraph "GitHub Pages"
        GHPages["GitHub Pages Server<br/>https://qwenlm.github.io/qwen-code-docs/"]
    end
    
    PushMain -->|"Triggers"| Runner
    Runner --> StepCheckout
    StepCheckout --> StepNode
    StepNode --> StepInstall
    StepInstall --> StepBuild
    StepBuild --> StepDeploy
    StepDeploy -->|"Publishes"| GHPages
```

**Sources:** [.github/workflows/deploy-docs.yml:1-38]()

### Workflow Configuration

**Trigger Configuration:**

```yaml
on:
  push:
    branches:
      - main
```

The workflow triggers automatically on every push to the `main` branch.

**Sources:** [.github/workflows/deploy-docs.yml:3-6]()

**Permissions:**

```yaml
permissions:
  contents: write
```

Grants write access to repository contents, required for GitHub Pages deployment.

**Sources:** [.github/workflows/deploy-docs.yml:8-9]()

### Workflow Steps

**1. Checkout Repository:**

```yaml
- name: Checkout
  uses: actions/checkout@v4
```

Clones the repository to the runner's workspace.

**Sources:** [.github/workflows/deploy-docs.yml:16-17]()

**2. Setup Node.js:**

```yaml
- name: Install Node.js
  uses: actions/setup-node@v3
  with:
    node-version: 18
    run_install: false
```

Installs Node.js version 18, matching the engine requirement in `package.json`.

**Sources:** [.github/workflows/deploy-docs.yml:19-23](), [website/package.json:63-66]()

**3. Install Dependencies:**

```yaml
- name: Install dependencies
  run: npm install
  working-directory: ./website
```

Installs all dependencies defined in `package.json` and `package-lock.json`.

**Sources:** [.github/workflows/deploy-docs.yml:25-27]()

**4. Build Website:**

```yaml
- name: Build website
  run: npm run build
  working-directory: ./website
```

Executes the build script which:
- Runs `next build` to generate static files
- Automatically runs `postbuild` to generate Pagefind search index
- Outputs everything to `./website/out/`

**Sources:** [.github/workflows/deploy-docs.yml:29-31]()

**5. Deploy to GitHub Pages:**

```yaml
- name: Deploy to GitHub Pages
  uses: peaceiris/actions-gh-pages@v3
  with:
    github_token: ${{ secrets.GITHUB_TOKEN }}
    publish_dir: ./website/out
```

Uses the `peaceiris/actions-gh-pages` action to:
- Push the `out/` directory to the `gh-pages` branch
- GitHub Pages automatically serves from this branch
- Available at `https://qwenlm.github.io/qwen-code-docs/`

**Sources:** [.github/workflows/deploy-docs.yml:33-37]()

## Asset Management

### Production Asset Prefix

The asset prefix system ensures all assets load correctly on GitHub Pages:

**Configuration Logic:**

```javascript
const isProduction = process.env.NODE_ENV === "production";
const assetPrefix = isProduction ? "/qwen-code-docs" : "";

export default withNextra({
  basePath: assetPrefix,
  assetPrefix: assetPrefix,
  // ...
});
```

**Effect on Asset URLs:**

| Environment | Asset Path | Full URL |
|-------------|-----------|----------|
| Development | `/_next/static/style.css` | `http://localhost:3000/_next/static/style.css` |
| Production | `/qwen-code-docs/_next/static/style.css` | `https://qwenlm.github.io/qwen-code-docs/_next/static/style.css` |

**Affected Assets:**

- CSS bundles: `_next/static/css/*.css`
- JavaScript bundles: `_next/static/chunks/*.js`
- Static files: `_next/static/media/*` (fonts, images)
- Public directory assets: `public/*`

**Sources:** [website/next.config.mjs:12-18]()

### Image Optimization Configuration

Static export requires image optimization to be disabled:

```javascript
images: {
  unoptimized: true, // mandatory, otherwise won't export
}
```

This setting:
- Disables Next.js Image Optimization API
- Serves images as-is without processing
- Required for `output: "export"` mode
- Images load directly from static files

**Sources:** [website/next.config.mjs:28-30]()

## Build Artifacts

### Output Directory Structure

After running `npm run build`, the `out/` directory contains:

```
out/
├── _next/
│   └── static/
│       ├── chunks/        # JavaScript bundles
│       ├── css/           # CSS bundles
│       └── media/         # Fonts and images
├── _pagefind/
│   ├── pagefind.js        # Search library
│   ├── pagefind-ui.js     # Search UI
│   ├── pagefind-ui.css    # Search styles
│   └── fragment/          # Search index fragments
├── en/
│   ├── index.html
│   ├── architecture.html
│   ├── cli/
│   │   └── index.html
│   └── ...
├── zh/                    # Chinese pages
├── de/                    # German pages
├── fr/                    # French pages
├── ru/                    # Russian pages
├── ja/                    # Japanese pages
└── index.html             # Root redirect
```

**Key Files:**

- **HTML files:** One per route with trailing slash (e.g., `/en/architecture/` → `en/architecture/index.html`)
- **Static assets:** Prefixed with `/qwen-code-docs` in production
- **Search index:** Self-contained in `_pagefind/` directory

**Sources:** [website/package.json:7-8](), [website/.gitignore:7-8]()

### Ignored Build Artifacts

The `.gitignore` file excludes build outputs from version control:

```
# Pagefind search index
_pagefind/

# Translation tool generated files
.temp-source-repo/
.source-docs/
last-sync.json
```

These files are regenerated on each build and should not be committed.

**Sources:** [website/.gitignore:1-9]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [translator/nextra-template/next.config.mjs](translator/nextra-template/next.config.mjs)
- [translator/nextra-template/tsconfig.json](translator/nextra-template/tsconfig.json)
- [website/next.config.mjs](website/next.config.mjs)
- [website/tsconfig.json](website/tsconfig.json)

</details>



## Purpose and Scope

This document details the primary configuration files that control the build process and development environment of the Qwen Code documentation website. Specifically, it covers:

- **`next.config.mjs`**: Next.js configuration with Nextra integration, asset prefixing for GitHub Pages, and internationalization settings
- **`tsconfig.json`**: TypeScript compiler configuration including module resolution and path aliases

For information about the deployment pipeline that uses these configurations, see [CI/CD Pipeline](#6.3). For details about package dependencies and build scripts, see [Dependencies and Scripts](#6.2).

---

## Next.js Configuration Architecture

The `next.config.mjs` file configures the Next.js framework with Nextra theme integration. The configuration is structured as a higher-order function where `withNextra` wraps the base Next.js configuration.

### Configuration Structure

```mermaid
graph TB
    subgraph "Configuration Composition"
        nextra_import["nextra import<br/>from 'nextra'"]
        nextra_call["nextra() function call<br/>Returns withNextra wrapper"]
        withNextra["withNextra HOF<br/>Higher-order function"]
        nextConfig["Next.js config object<br/>Base configuration"]
        finalConfig["Final exported config<br/>Merged configuration"]
    end
    
    subgraph "Nextra Options"
        latex["latex: true<br/>LaTeX rendering support"]
        search["search.codeblocks: false<br/>Search configuration"]
        contentDir["contentDirBasePath: '/'<br/>Content directory"]
        localeLinks["unstable_shouldAddLocaleToLinks: true<br/>Locale URL handling"]
    end
    
    subgraph "Next.js Options"
        reactStrict["reactStrictMode: true<br/>React strict mode"]
        basePath["basePath: assetPrefix<br/>URL base path"]
        assetPfx["assetPrefix: assetPrefix<br/>Asset URL prefix"]
        i18n["i18n configuration<br/>6 locales"]
        output["output: 'export'<br/>Static site generation"]
        trailingSlash["trailingSlash: true<br/>URL format"]
        images["images.unoptimized: true<br/>Static export compatibility"]
    end
    
    subgraph "Environment Detection"
        NODE_ENV["process.env.NODE_ENV<br/>Environment variable"]
        isProduction["isProduction const<br/>Boolean check"]
        assetPrefixValue["assetPrefix value<br/>'/qwen-code-docs' or ''"]
    end
    
    nextra_import --> nextra_call
    nextra_call --> withNextra
    
    latex --> nextra_call
    search --> nextra_call
    contentDir --> nextra_call
    localeLinks --> nextra_call
    
    withNextra --> finalConfig
    nextConfig --> withNextra
    
    reactStrict --> nextConfig
    basePath --> nextConfig
    assetPfx --> nextConfig
    i18n --> nextConfig
    output --> nextConfig
    trailingSlash --> nextConfig
    images --> nextConfig
    
    NODE_ENV --> isProduction
    isProduction --> assetPrefixValue
    assetPrefixValue --> basePath
    assetPrefixValue --> assetPfx
```

**Sources:** [website/next.config.mjs:1-31]()

### Nextra Integration

The configuration begins by importing and invoking the `nextra` function with theme-specific options:

| Option | Value | Purpose |
|--------|-------|---------|
| `latex` | `true` | Enables LaTeX math rendering in MDX content |
| `search.codeblocks` | `false` | Excludes code blocks from search indexing |
| `contentDirBasePath` | `"/"` | Sets the base path for content directory resolution |
| `unstable_shouldAddLocaleToLinks` | `true` | Ensures locale prefixes are added to all internal links |

The `nextra()` call returns a `withNextra` higher-order function that wraps the Next.js configuration object.

**Sources:** [website/next.config.mjs:3-10]()

### Asset Prefix Configuration

The configuration implements environment-aware asset prefixing for GitHub Pages deployment:

```mermaid
graph LR
    subgraph "Asset Prefix Logic"
        env["NODE_ENV variable"]
        check["isProduction check<br/>line 12"]
        dev["Development:<br/>assetPrefix = ''"]
        prod["Production:<br/>assetPrefix = '/qwen-code-docs'"]
        basePathConfig["basePath config<br/>line 17"]
        assetPrefixConfig["assetPrefix config<br/>line 18"]
    end
    
    env -->|"=== 'production'"| check
    check -->|true| prod
    check -->|false| dev
    
    prod --> basePathConfig
    prod --> assetPrefixConfig
    dev --> basePathConfig
    dev --> assetPrefixConfig
```

**Sources:** [website/next.config.mjs:12-18]()

The `assetPrefix` value is applied to two configuration properties:
- **`basePath`**: Sets the base URL path for the application (line 17)
- **`assetPrefix`**: Prefixes all static asset URLs (line 18)

In production, all routes are prefixed with `/qwen-code-docs` to match the GitHub Pages deployment URL structure (`https://qwenlm.github.io/qwen-code-docs/`). In development, no prefix is applied for local testing.

### Internationalization Configuration

The `i18n` object defines multi-language support:

| Property | Value | Description |
|----------|-------|-------------|
| `locales` | `["en", "zh", "de", "fr", "ru", "ja"]` | Supported language codes |
| `defaultLocale` | `"en"` | Fallback language |

This configuration enables the `[lang]` dynamic route parameter and integrates with the `nextra/locales` middleware for language detection and routing. For details on how language routing works, see [Language Routing and Detection](#4.1).

**Sources:** [website/next.config.mjs:19-22]()

### Static Export Configuration

The configuration includes several settings required for static site generation:

```mermaid
graph TD
    subgraph "Static Export Settings"
        output["output: 'export'<br/>line 26"]
        trailingSlash["trailingSlash: true<br/>line 27"]
        images["images.unoptimized: true<br/>line 29"]
        eslint["eslint.ignoreDuringBuilds: true<br/>line 24"]
    end
    
    subgraph "Build Behavior"
        staticHTML["Generates static HTML<br/>No Node.js server required"]
        urlFormat["URLs end with /<br/>Compatible with file systems"]
        imageHandling["Images served as-is<br/>No optimization pipeline"]
        buildProcess["Continues despite linting errors<br/>Speeds up builds"]
    end
    
    output --> staticHTML
    trailingSlash --> urlFormat
    images --> imageHandling
    eslint --> buildProcess
```

**Sources:** [website/next.config.mjs:23-30]()

The `output: "export"` setting is critical—it instructs Next.js to generate a fully static site that can be deployed to any static hosting service (GitHub Pages, Netlify, etc.) without requiring a Node.js server. The `images.unoptimized: true` setting is mandatory for static export, as the Next.js image optimization API requires a server runtime.

---

## TypeScript Configuration

The `tsconfig.json` file configures the TypeScript compiler for the Next.js application. It defines compiler options, module resolution strategies, and file inclusion patterns.

### Compiler Options

The following table summarizes the key compiler options:

| Option | Value | Purpose |
|--------|-------|---------|
| `lib` | `["dom", "dom.iterable", "esnext"]` | Include DOM and ES2022+ type definitions |
| `allowJs` | `true` | Allow importing `.js` and `.jsx` files |
| `skipLibCheck` | `true` | Skip type checking of declaration files for faster compilation |
| `strict` | `false` | Disable strict type checking mode |
| `noEmit` | `true` | Do not emit compiled JavaScript files (Next.js handles compilation) |
| `incremental` | `true` | Enable incremental compilation for faster rebuilds |
| `jsx` | `"preserve"` | Keep JSX syntax intact for Next.js to process |
| `module` | `"esnext"` | Use ES module syntax |
| `esModuleInterop` | `true` | Enable CommonJS/ES module interoperability |
| `moduleResolution` | `"bundler"` | Use bundler-style module resolution (TypeScript 5.0+) |
| `resolveJsonModule` | `true` | Allow importing `.json` files |
| `isolatedModules` | `true` | Ensure each file can be safely transpiled in isolation |

**Sources:** [website/tsconfig.json:2-14]()

### Module Resolution and Path Aliases

```mermaid
graph TB
    subgraph "Path Resolution Configuration"
        baseUrl["baseUrl: '.'<br/>line 20"]
        pathsConfig["paths configuration<br/>line 21-23"]
        atSlash["'@/*': ['./src/*']<br/>Path alias"]
    end
    
    subgraph "Module Resolution"
        bundlerMode["moduleResolution: 'bundler'<br/>line 11"]
        resolveJson["resolveJsonModule: true<br/>line 12"]
        esInterop["esModuleInterop: true<br/>line 10"]
    end
    
    subgraph "Import Behavior"
        importExample["import { X } from '@/components/Y'"]
        resolvedPath["Resolves to:<br/>./src/components/Y"]
        jsonImport["import data from './file.json'"]
        commonjsImport["import lib = require('lib')"]
    end
    
    baseUrl --> pathsConfig
    pathsConfig --> atSlash
    atSlash --> importExample
    importExample --> resolvedPath
    
    bundlerMode --> resolvedPath
    resolveJson --> jsonImport
    esInterop --> commonjsImport
```

**Sources:** [website/tsconfig.json:20-23]()

The `baseUrl` is set to `"."` (project root), and the `paths` object defines a single alias:
- **`@/*`** → **`./src/*`**: Enables absolute imports from the `src` directory using the `@/` prefix

This alias is used throughout the codebase for cleaner imports, e.g., `import { CustomNavbar } from '@/components/navbar'` instead of relative paths like `import { CustomNavbar } from '../../components/navbar'`.

### Next.js Plugin Integration

The configuration includes the Next.js TypeScript plugin:

```json
"plugins": [
  {
    "name": "next"
  }
]
```

This plugin provides IDE integration and type checking for Next.js-specific features like App Router route handlers, server components, and configuration files.

**Sources:** [website/tsconfig.json:15-19]()

### File Inclusion and Exclusion

The configuration specifies which files TypeScript should process:

| Property | Value | Purpose |
|----------|-------|---------|
| `include` | `["next-env.d.ts", ".next/types/**/*.ts", "**/*.ts", "**/*.tsx"]` | Include all TypeScript files and Next.js generated types |
| `exclude` | `["node_modules"]` | Exclude third-party dependencies |

The `next-env.d.ts` file is automatically generated by Next.js and contains type definitions for the framework. The `.next/types/**/*.ts` pattern includes type definitions generated by the Next.js build process (e.g., route types, page types).

**Sources:** [website/tsconfig.json:25-27]()

---

## Configuration Dependencies

The following diagram illustrates how configuration files interact with other parts of the build system:

```mermaid
graph TD
    subgraph "Configuration Files"
        nextConfig["next.config.mjs<br/>Next.js + Nextra config"]
        tsConfig["tsconfig.json<br/>TypeScript config"]
        packageJson["package.json<br/>Dependencies and scripts"]
    end
    
    subgraph "Build Tools"
        nextjsCLI["next CLI<br/>dev, build, start commands"]
        tsc["TypeScript Compiler<br/>Type checking"]
        nextra["Nextra Framework<br/>MDX processing"]
    end
    
    subgraph "Runtime Components"
        appRouter["App Router<br/>app/[lang]/[[...mdxPath]]"]
        mdxPages["MDX Pages<br/>content/**/*.md"]
        components["React Components<br/>src/components"]
    end
    
    subgraph "Build Output"
        outDir["out/ directory<br/>Static HTML/CSS/JS"]
        typeDefinitions[".next/types/<br/>Generated types"]
    end
    
    packageJson --> nextjsCLI
    nextConfig --> nextjsCLI
    tsConfig --> tsc
    
    nextjsCLI --> nextra
    nextConfig --> nextra
    
    nextra --> mdxPages
    nextra --> appRouter
    
    tsc --> components
    tsConfig --> typeDefinitions
    
    appRouter --> outDir
    mdxPages --> outDir
    components --> outDir
    typeDefinitions --> components
```

**Sources:** [website/next.config.mjs:1-31](), [website/tsconfig.json:1-27]()

The configuration files form the foundation of the build process:
1. `package.json` defines the `build` script that invokes `next build`
2. `next.config.mjs` configures Next.js behavior, including Nextra integration via `withNextra`
3. The Nextra framework processes MDX files according to configuration settings
4. `tsconfig.json` governs TypeScript compilation and type checking
5. The Next.js compiler generates type definitions in `.next/types/`
6. Components import using path aliases defined in `tsconfig.json`
7. The final static site is exported to the `out/` directory

---

## Template Configuration Variant

The repository includes a template configuration in `translator/nextra-template/` with minor differences from the main website configuration:

### Differences in `translator/nextra-template/next.config.mjs`

| Aspect | Main Website | Template |
|--------|-------------|----------|
| Asset prefix source | Hardcoded `"/qwen-code-docs"` | Imported from `asset-prefix.mjs` via `getAssetPrefix()` |
| Locale source | Hardcoded array | Imported from `asset-prefix.mjs` via `locales` |
| Redirects | Not configured | Commented-out redirect logic for locale-to-page routing |

**Sources:** [translator/nextra-template/next.config.mjs:2-38]()

This template configuration uses external modules for flexibility, allowing the translator tool to programmatically modify asset prefixes and supported locales without editing the configuration file directly.

### Differences in `translator/nextra-template/tsconfig.json`

The template configuration includes two additional files in the `include` array:
- `"asset-prefix.mjs"` (line 29)
- `"next.config.mjs"` (line 30)

These additions ensure TypeScript recognizes type information from the configuration files themselves, which is useful for tooling and IDE support.

**Sources:** [translator/nextra-template/tsconfig.json:24-32]()

---

## Configuration Best Practices

Based on the architecture of this project, the following practices are implemented:

1. **Environment-aware asset prefixing**: The `assetPrefix` is computed at build time based on `NODE_ENV`, ensuring correct URL generation for both local development and GitHub Pages deployment.

2. **Static export compatibility**: The combination of `output: "export"`, `images.unoptimized: true`, and `trailingSlash: true` ensures the site can be deployed to any static hosting service.

3. **Path aliases for maintainability**: The `@/*` alias in `tsconfig.json` enables absolute imports from the `src` directory, reducing the fragility of relative import paths as the project structure evolves.

4. **Nextra integration at the config level**: Using `withNextra` as a higher-order function keeps Nextra-specific settings isolated from core Next.js configuration, making it easier to understand which settings belong to which framework.

5. **Build optimization via compiler options**: Settings like `incremental: true`, `skipLibCheck: true`, and `noEmit: true` optimize compilation speed without sacrificing type safety in application code.

**Sources:** [website/next.config.mjs:1-31](), [website/tsconfig.json:1-27]()

---

# Page: Dependencies and Scripts

# Dependencies and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [website/.gitignore](website/.gitignore)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)

</details>



This document details the npm dependencies and build scripts defined in [website/package.json:1-67](), explaining how they support the Next.js-based static documentation site. This page focuses specifically on package management and build automation. For Next.js and TypeScript configuration settings, see [Configuration Files](#6.1). For the automated deployment workflow that executes these scripts, see [CI/CD Pipeline](#6.3).

## Dependency Architecture Overview

The project uses a layered dependency structure where framework dependencies support the documentation system, UI libraries provide component primitives, and build tools enable static site generation with search indexing.

```mermaid
graph TB
    subgraph "Framework Layer"
        next["next<br/>^14.0.0"]
        nextra["nextra<br/>^4.3.0"]
        nextra_theme["nextra-theme-docs<br/>^4.3.0"]
    end
    
    subgraph "UI Component Libraries"
        radix_dialog["@radix-ui/react-dialog<br/>^1.1.14"]
        radix_dropdown["@radix-ui/react-dropdown-menu<br/>^2.1.15"]
        radix_tabs["@radix-ui/react-tabs<br/>^1.1.12"]
        radix_tooltip["@radix-ui/react-tooltip<br/>^1.2.7"]
        radix_others["13 other @radix-ui packages"]
    end
    
    subgraph "Styling System"
        tailwindcss["tailwindcss<br/>^4.1.10"]
        tailwindcss_postcss["@tailwindcss/postcss<br/>^4.1.10"]
        autoprefixer["autoprefixer<br/>^10.4.21"]
        tw_animate["tw-animate-css<br/>^1.2.4"]
    end
    
    subgraph "Build Tools (devDependencies)"
        pagefind["pagefind<br/>^1.4.0"]
        typescript["typescript<br/>^5.0.0"]
        tsup["tsup<br/>^8.0.0"]
        tsx["tsx<br/>^4.6.0"]
    end
    
    subgraph "Utility Libraries"
        next_themes["next-themes<br/>^0.4.6"]
        lucide["lucide-react<br/>^0.539.0"]
        clsx["clsx<br/>^2.0.0"]
        cva["class-variance-authority<br/>^0.7.0"]
    end
    
    next --> nextra
    nextra --> nextra_theme
    
    nextra_theme --> radix_dialog
    nextra_theme --> radix_dropdown
    nextra_theme --> radix_tabs
    nextra_theme --> radix_tooltip
    nextra_theme --> radix_others
    
    next --> tailwindcss
    tailwindcss --> tailwindcss_postcss
    tailwindcss --> autoprefixer
    tailwindcss --> tw_animate
    
    next --> next_themes
    nextra_theme --> lucide
    
    style next fill:#e0e0e0
    style nextra fill:#e0e0e0
    style pagefind fill:#e0e0e0
```

**Sources:** [website/package.json:20-46](), [website/package.json:48-61]()

## Core Framework Dependencies

The documentation system is built on Next.js with Nextra extensions for MDX-based documentation.

| Dependency | Version | Purpose |
|------------|---------|---------|
| `next` | ^14.0.0 | React framework for static site generation with App Router |
| `nextra` | ^4.3.0 | Documentation framework built on Next.js, provides MDX processing |
| `nextra-theme-docs` | ^4.3.0 | Pre-built documentation theme with sidebar navigation and search |

The `next` package provides the foundation with App Router support, enabling the dynamic routing pattern `[lang]/[[...mdxPath]]` used for multi-language documentation. The `nextra` package extends Next.js with MDX compilation capabilities and metadata extraction, while `nextra-theme-docs` provides the documentation-specific UI components and layouts referenced in [website/app/\[lang\]/layout.tsx]().

**Sources:** [website/package.json:40-43]()

## UI Component Library Dependencies

The project uses Radix UI as the primitive component library for building accessible UI elements. All Radix packages are production dependencies.

### Radix UI Components

```mermaid
graph LR
    subgraph "Radix UI Primitives (16 packages)"
        alert["@radix-ui/react-alert-dialog"]
        avatar["@radix-ui/react-avatar"]
        checkbox["@radix-ui/react-checkbox"]
        dialog["@radix-ui/react-dialog"]
        dropdown["@radix-ui/react-dropdown-menu"]
        label["@radix-ui/react-label"]
        navigation["@radix-ui/react-navigation-menu"]
        popover["@radix-ui/react-popover"]
        progress["@radix-ui/react-progress"]
        select["@radix-ui/react-select"]
        separator["@radix-ui/react-separator"]
        slot["@radix-ui/react-slot"]
        switch["@radix-ui/react-switch"]
        tabs["@radix-ui/react-tabs"]
        tooltip["@radix-ui/react-tooltip"]
    end
    
    subgraph "Dev-Only Radix UI"
        accordion["@radix-ui/react-accordion (dev)"]
        aspect["@radix-ui/react-aspect-ratio (dev)"]
    end
    
    subgraph "Custom Components"
        CustomNavbar[CustomNavbar component]
        LanguageDropdown[LanguageDropdown component]
        IndexPage[Landing page components]
    end
    
    dropdown --> CustomNavbar
    navigation --> CustomNavbar
    dropdown --> LanguageDropdown
    dialog --> IndexPage
    tabs --> IndexPage
    tooltip --> IndexPage
```

**Key Radix UI Dependencies:**

- **@radix-ui/react-dialog** (^1.1.14): Used for modal overlays and alert dialogs
- **@radix-ui/react-dropdown-menu** (^2.1.15): Powers the language selector dropdown in [website/app/components/LanguageDropdown.tsx]()
- **@radix-ui/react-navigation-menu** (^1.2.13): Enables the custom navbar component
- **@radix-ui/react-tabs** (^1.1.12): Provides tabbed interfaces in documentation pages
- **@radix-ui/react-tooltip** (^1.2.7): Adds accessible tooltips throughout the UI

All Radix UI components are unstyled primitives that are styled using the Tailwind CSS utility classes defined in [website/app/globals.css]().

**Sources:** [website/package.json:21-35]()

### Supporting UI Libraries

| Dependency | Version | Purpose |
|------------|---------|---------|
| `lucide-react` | ^0.539.0 | Icon library providing SVG icons |
| `class-variance-authority` | ^0.7.0 | Utility for building variant-based component APIs |
| `clsx` | ^2.0.0 | Conditional className composition |
| `tailwind-merge` | ^3.0.1 | Merges Tailwind CSS classes intelligently |
| `sonner` | ^2.0.5 | Toast notification system |

The `class-variance-authority` package enables type-safe component variants, while `clsx` and `tailwind-merge` work together to handle conditional and conflicting Tailwind classes.

**Sources:** [website/package.json:37-45]()

## Styling Dependencies

The styling system combines Tailwind CSS v4 with custom CSS processing tools.

### Tailwind CSS Ecosystem

```mermaid
graph TD
    tailwindcss["tailwindcss<br/>v4.1.10<br/>(devDependency)"]
    postcss["@tailwindcss/postcss<br/>v4.1.10<br/>(devDependency)"]
    autoprefixer["autoprefixer<br/>v10.4.21<br/>(dependency)"]
    tw_animate["tw-animate-css<br/>v1.2.4<br/>(dependency)"]
    tailwind_animate["tailwindcss-animate<br/>v1.0.7<br/>(devDependency)"]
    
    subgraph "Build Process"
        globals_css["app/globals.css"]
        next_build["next build"]
        compiled_css["Compiled CSS output"]
    end
    
    tailwindcss --> postcss
    postcss --> next_build
    autoprefixer --> next_build
    globals_css --> next_build
    tw_animate --> globals_css
    tailwind_animate --> tailwindcss
    next_build --> compiled_css
    
    style tailwindcss fill:#e0e0e0
    style postcss fill:#e0e0e0
```

**Tailwind CSS Configuration:**

- **tailwindcss** (^4.1.10, dev): Core Tailwind CSS framework, version 4 with new PostCSS plugin architecture
- **@tailwindcss/postcss** (^4.1.10, dev): PostCSS plugin for Tailwind v4, processes utility classes during build
- **autoprefixer** (^10.4.21): Adds vendor prefixes to CSS for browser compatibility
- **tw-animate-css** (^1.2.4): Animation utilities imported in [website/app/globals.css]()
- **tailwindcss-animate** (^1.0.7, dev): Additional animation utilities for Tailwind

The Tailwind configuration integrates with Next.js's build process through the PostCSS plugin, processing the utility classes defined in [website/app/globals.css:1-20]() and custom component styles.

**Sources:** [website/package.json:36](), [website/package.json:46](), [website/package.json:51](), [website/package.json:57-58]()

## Theme and State Management

| Dependency | Version | Purpose |
|------------|---------|---------|
| `next-themes` | ^0.4.6 | Theme (light/dark mode) management for Next.js |

The `next-themes` package provides client-side theme persistence and system theme detection, integrating with the theme variables defined in [website/app/globals.css]() using the `oklch` color space.

**Sources:** [website/package.json:41]()

## Build Tool Dependencies (devDependencies)

Development dependencies support TypeScript compilation, search indexing, and build optimization.

### TypeScript Toolchain

```mermaid
graph LR
    subgraph "TypeScript Compilation"
        typescript["typescript<br/>v5.0.0"]
        types_node["@types/node<br/>v24.3.0"]
        types_react["@types/react<br/>v18.0.0"]
        types_react_dom["@types/react-dom<br/>v18.0.0"]
    end
    
    subgraph "Build Utilities"
        tsup["tsup<br/>v8.0.0"]
        tsx["tsx<br/>v4.6.0"]
    end
    
    subgraph "Source Files"
        tsx_files["*.tsx, *.ts files"]
        tsconfig["tsconfig.json"]
    end
    
    tsconfig --> typescript
    types_node --> typescript
    types_react --> typescript
    types_react_dom --> typescript
    tsx_files --> typescript
    
    typescript --> tsup
    typescript --> tsx
```

- **typescript** (^5.0.0): TypeScript compiler, configured via [website/tsconfig.json]()
- **@types/node** (24.3.0): Node.js type definitions
- **@types/react** (^18.0.0): React type definitions
- **@types/react-dom** (^18.0.0): React DOM type definitions
- **tsup** (^8.0.0): TypeScript bundler for building libraries
- **tsx** (^4.6.0): TypeScript execution for Node.js scripts

**Sources:** [website/package.json:52-54](), [website/package.json:59-61]()

### Search Indexing Tool

The `pagefind` package (^1.4.0) is a critical development dependency that generates the client-side search index after the static site build completes.

```mermaid
graph LR
    subgraph "Pagefind Platform Binaries"
        pagefind_main["pagefind<br/>v1.4.0"]
        darwin_arm64["@pagefind/darwin-arm64"]
        darwin_x64["@pagefind/darwin-x64"]
        linux_arm64["@pagefind/linux-arm64"]
        linux_x64["@pagefind/linux-x64"]
        windows_x64["@pagefind/windows-x64"]
        freebsd_x64["@pagefind/freebsd-x64"]
    end
    
    subgraph "Build Output"
        out_dir["out/ directory"]
        pagefind_index["out/_pagefind/ directory"]
    end
    
    pagefind_main --> darwin_arm64
    pagefind_main --> darwin_x64
    pagefind_main --> linux_arm64
    pagefind_main --> linux_x64
    pagefind_main --> windows_x64
    pagefind_main --> freebsd_x64
    
    out_dir --> pagefind_main
    pagefind_main --> pagefind_index
    
    style pagefind_main fill:#e0e0e0
```

The `pagefind` CLI includes platform-specific optional dependencies for macOS (arm64/x64), Linux (arm64/x64), Windows (x64), and FreeBSD (x64). During installation, only the appropriate platform binary is downloaded. The generated search index in `out/_pagefind/` enables client-side full-text search without a backend server.

**Sources:** [website/package.json:55](), [website/package-lock.json:1290-1373]()

### Additional Development Tools

| Dependency | Version | Purpose |
|------------|---------|---------|
| `react-day-picker` | ^9.9.0 | Date picker component for forms |
| `@radix-ui/react-accordion` | ^1.2.12 | Accordion component for collapsible content |
| `@radix-ui/react-aspect-ratio` | ^1.1.7 | Aspect ratio container component |

These packages are marked as devDependencies, likely used in development tooling or example code rather than the production site.

**Sources:** [website/package.json:49-50](), [website/package.json:56]()

## NPM Scripts

The [website/package.json:5-8]() defines three npm scripts that orchestrate the development and build process.

### Script Definitions

```mermaid
graph LR
    subgraph "npm run dev"
        dev_cmd["next dev"]
        dev_server["Development server<br/>http://localhost:3000"]
        hot_reload["Hot module reload"]
    end
    
    subgraph "npm run build"
        build_cmd["next build"]
        static_gen["Static site generation"]
        out_dir["out/ directory"]
        postbuild["postbuild hook"]
    end
    
    subgraph "npm run postbuild"
        pagefind_cmd["pagefind --site out<br/>--output-path out/_pagefind"]
        search_index["_pagefind/ search index"]
    end
    
    dev_cmd --> dev_server
    dev_server --> hot_reload
    
    build_cmd --> static_gen
    static_gen --> out_dir
    out_dir --> postbuild
    postbuild --> pagefind_cmd
    pagefind_cmd --> search_index
    
    style build_cmd fill:#e0e0e0
    style pagefind_cmd fill:#e0e0e0
```

### 1. Development Script

**Command:** `npm run dev`  
**Execution:** `next dev`

Starts the Next.js development server with hot module replacement. The server runs on `http://localhost:3000` and automatically reloads when source files change. This script is used during local development but not in the CI/CD pipeline.

**Sources:** [website/package.json:6]()

### 2. Build Script

**Command:** `npm run build`  
**Execution:** `next build`

Generates the static site export. This script:

1. Compiles TypeScript files using the configuration in [website/tsconfig.json]()
2. Processes MDX files through the Nextra pipeline
3. Executes static site generation for all routes defined by `generateStaticParams` in [website/app/\[lang\]/\[\[...mdxPath\]\]/page.tsx]()
4. Bundles and optimizes JavaScript and CSS assets
5. Outputs the complete static site to the `out/` directory
6. Automatically triggers the `postbuild` script upon completion

The Next.js configuration [website/next.config.mjs]() specifies `output: "export"` to enable static HTML generation for all pages.

**Sources:** [website/package.json:7]()

### 3. Post-Build Script

**Command:** `npm run postbuild`  
**Execution:** `pagefind --site out --output-path out/_pagefind`

The `postbuild` script runs automatically after `npm run build` completes. It invokes the Pagefind CLI to:

1. Scan all HTML files in the `out/` directory
2. Extract searchable content from HTML elements
3. Build a search index with word frequency and position data
4. Generate search UI assets and WebAssembly modules
5. Write the index to `out/_pagefind/` directory

The generated index enables client-side search functionality without requiring a backend server. The Pagefind search UI is integrated into the Nextra theme.

**Sources:** [website/package.json:8]()

## Build Script Workflow

The following diagram shows how npm scripts are executed in both local development and CI/CD environments.

```mermaid
graph TB
    subgraph "Local Development"
        local_dev["npm run dev"]
        next_dev["next dev"]
        localhost["localhost:3000"]
        
        local_dev --> next_dev
        next_dev --> localhost
    end
    
    subgraph "Production Build (Local or CI)"
        build_start["npm run build"]
        next_build["next build"]
        typescript_compile["TypeScript compilation"]
        mdx_process["MDX processing"]
        static_gen["Static generation<br/>generateStaticParams()"]
        asset_bundle["Asset bundling"]
        out_written["out/ directory written"]
        
        build_start --> next_build
        next_build --> typescript_compile
        next_build --> mdx_process
        next_build --> static_gen
        next_build --> asset_bundle
        typescript_compile --> out_written
        mdx_process --> out_written
        static_gen --> out_written
        asset_bundle --> out_written
    end
    
    subgraph "Post-Build Automation"
        postbuild_trigger["postbuild hook triggered"]
        pagefind_exec["pagefind CLI execution"]
        html_scan["Scan out/**/*.html"]
        index_gen["Generate search index"]
        pagefind_out["out/_pagefind/ written"]
        
        out_written --> postbuild_trigger
        postbuild_trigger --> pagefind_exec
        pagefind_exec --> html_scan
        html_scan --> index_gen
        index_gen --> pagefind_out
    end
    
    subgraph "GitHub Actions Deploy"
        gh_actions["GitHub Actions workflow"]
        npm_install["npm install"]
        npm_build["npm run build"]
        deploy["Deploy to GitHub Pages"]
        
        gh_actions --> npm_install
        npm_install --> npm_build
        npm_build --> deploy
        pagefind_out --> deploy
    end
    
    style next_build fill:#e0e0e0
    style pagefind_exec fill:#e0e0e0
    style npm_build fill:#e0e0e0
```

**CI/CD Integration:**

The GitHub Actions workflow at [.github/workflows/deploy-docs.yml:25-31]() executes these scripts in sequence:

1. `npm install` - Installs all dependencies from [website/package.json]()
2. `npm run build` - Builds the static site and triggers `postbuild` automatically
3. `peaceiris/actions-gh-pages@v3` - Deploys the `out/` directory to GitHub Pages

**Sources:** [website/package.json:5-8](), [.github/workflows/deploy-docs.yml:25-31]()

## Engine Requirements

The [website/package.json:63-66]() specifies minimum runtime requirements:

```json
"engines": {
  "node": ">=18.0.0",
  "npm": ">=8.0.0"
}
```

**Node.js 18.0.0+**: Required for:
- Next.js 14's use of Node.js 18+ APIs
- Native ES modules support
- Fetch API availability
- Updated V8 JavaScript engine features

**npm 8.0.0+**: Required for:
- Lockfile v2/v3 format support in [website/package-lock.json]()
- Improved peer dependency resolution
- Workspace features (though not used in this project)

The GitHub Actions workflow enforces Node.js 18 at [.github/workflows/deploy-docs.yml:22]() to ensure consistency between local development and CI/CD environments.

**Sources:** [website/package.json:63-66](), [.github/workflows/deploy-docs.yml:20-23]()

## Dependency Version Management

```mermaid
graph TD
    package_json["package.json<br/>Semantic version ranges"]
    package_lock["package-lock.json<br/>Exact resolved versions"]
    npm_install["npm install"]
    node_modules["node_modules/<br/>Installed packages"]
    
    subgraph "Version Resolution"
        caret["Caret ranges (^)<br/>Allow minor/patch updates"]
        tilde["Tilde ranges (~)<br/>Allow patch updates only"]
        exact["Exact versions<br/>Pin specific version"]
    end
    
    package_json --> caret
    package_json --> tilde
    package_json --> exact
    
    caret --> npm_install
    tilde --> npm_install
    exact --> npm_install
    
    npm_install --> package_lock
    package_lock --> node_modules
    
    style package_json fill:#e0e0e0
    style package_lock fill:#e0e0e0
```

**Version Range Strategy:**

- **Caret (^)**: Most dependencies use caret ranges (e.g., `^4.3.0`), allowing automatic minor and patch version updates within the same major version
- **Exact versions**: Only `@types/node` uses an exact version (`24.3.0`) to ensure type compatibility
- **Lock file**: [website/package-lock.json]() locks all dependencies to specific resolved versions, ensuring reproducible builds across environments

When `npm install` runs, it respects the exact versions in `package-lock.json` unless explicitly updating with `npm update` or `npm install <package>@latest`.

**Sources:** [website/package.json:20-61](), [website/package-lock.json:1-58]()

## Package Metadata

The package metadata provides project identification and licensing information:

```json
{
  "name": "website",
  "version": "1.0.0",
  "description": "Multilingual documentation site providing AI-powered automatic translation and high-quality localized documentation experience for the Qwen Code project",
  "keywords": ["qwen", "code", "documentation", "translation", "ai", "nextra"],
  "author": "Qwen Code Docs Team",
  "license": "MIT"
}
```

The package is named `website` to indicate its purpose within the monorepo structure (though this is currently the only package). The MIT license applies to the documentation website code, while the font assets in [website/public/fonts/]() have separate SIL OFL licensing as documented in [Font Assets](#7).

**Sources:** [website/package.json:2-19]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [website/.gitignore](website/.gitignore)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)

</details>



This document describes the automated Continuous Integration and Continuous Deployment (CI/CD) pipeline that builds and deploys the Qwen Code documentation website to GitHub Pages. The pipeline is implemented using GitHub Actions and executes whenever changes are pushed to the main branch.

For information about build configuration and dependencies, see [Dependencies and Scripts](#6.2). For details on Next.js and TypeScript configuration, see [Configuration Files](#6.1). For static asset handling, see [Asset Management](#6.4).

## Pipeline Overview

The CI/CD pipeline is defined in the workflow file [.github/workflows/deploy-docs.yml:1-38]() and implements a single-job workflow named `build-and-deploy` that runs on GitHub-hosted `ubuntu-latest` runners. The workflow has `contents: write` permissions to enable deployment to the `gh-pages` branch.

**Workflow Architecture**

```mermaid
graph TD
    PushEvent["Push to main branch<br/>.github/workflows/deploy-docs.yml:4-6"] --> WorkflowTrigger["GitHub Actions Trigger"]
    
    WorkflowTrigger --> Job["build-and-deploy job<br/>runs-on: ubuntu-latest"]
    
    Job --> Step1["Checkout Step<br/>actions/checkout@v4"]
    Job --> Step2["Setup Node.js Step<br/>actions/setup-node@v3<br/>node-version: 18"]
    Job --> Step3["Install Dependencies<br/>npm install in ./website"]
    Job --> Step4["Build Website<br/>npm run build in ./website"]
    Job --> Step5["Deploy to GitHub Pages<br/>peaceiris/actions-gh-pages@v3"]
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    
    Step5 --> GHPages["GitHub Pages<br/>gh-pages branch"]
    GHPages --> LiveSite["https://qwenlm.github.io/qwen-code-docs/"]
```

Sources: [.github/workflows/deploy-docs.yml:1-38]()

## Trigger Configuration

The workflow is configured to trigger on push events to the `main` branch exclusively:

```yaml
on:
  push:
    branches:
      - main
```

This means the pipeline executes automatically whenever commits are pushed to `main`, whether through direct pushes, merged pull requests, or other Git operations targeting that branch. No manual intervention is required to initiate deployments.

Sources: [.github/workflows/deploy-docs.yml:3-6]()

## Environment Setup

### Checkout Step

The first step uses the `actions/checkout@v4` action to clone the repository contents into the runner's workspace. This provides access to all source files, configuration, and content needed for the build.

Sources: [.github/workflows/deploy-docs.yml:16-17]()

### Node.js Installation

The `actions/setup-node@v3` action installs Node.js version 18, which is the minimum version required by the project as specified in [website/package.json:63-66](). The action configures the environment with the specified Node.js runtime and npm package manager.

```yaml
- name: Install Node.js
  uses: actions/setup-node@v3
  with:
    node-version: 18
    run_install: false
```

The `run_install: false` parameter prevents automatic dependency installation at this stage, allowing explicit control over when dependencies are installed.

Sources: [.github/workflows/deploy-docs.yml:19-23](), [website/package.json:63-66]()

## Dependency Installation

The dependency installation step runs `npm install` in the `./website` directory:

```yaml
- name: Install dependencies
  run: npm install
  working-directory: ./website
```

This installs all packages defined in [website/package.json:20-62](), including:

| Dependency Category | Key Packages | Purpose |
|-------------------|-------------|---------|
| **Core Framework** | `next@^14.0.0`, `nextra@^4.3.0`, `nextra-theme-docs@^4.3.0` | Static site generation and documentation theme |
| **UI Components** | Multiple `@radix-ui/react-*` packages | Component library for UI elements |
| **Styling** | `tailwindcss@^4.1.10`, `autoprefixer@^10.4.21`, `tw-animate-css@^1.2.4` | CSS framework and utilities |
| **Build Tools** | `pagefind@^1.4.0`, `typescript@^5.0.0`, `tsup@^8.0.0` | Search indexing, TypeScript compilation, bundling |

The installation uses the exact versions specified in [website/package-lock.json:1-4]() to ensure reproducible builds across environments.

Sources: [.github/workflows/deploy-docs.yml:25-27](), [website/package.json:20-62](), [website/package-lock.json:1-10]()

## Build Process

### Main Build Execution

The build step executes `npm run build` in the `./website` directory:

```yaml
- name: Build website
  run: npm run build
  working-directory: ./website
```

This invokes the `build` script defined in [website/package.json:7]() which runs `next build`. The Next.js build process:

1. Compiles TypeScript source files according to `tsconfig.json`
2. Processes MDX content files from all language directories (`content/en`, `content/zh`, etc.)
3. Generates static HTML pages for all routes via `generateStaticParams`
4. Optimizes CSS using Tailwind CSS and PostCSS
5. Bundles and optimizes JavaScript assets
6. Outputs all static files to the `out/` directory

**Build Process Flow**

```mermaid
graph LR
    Source["Source Files<br/>*.tsx, *.ts, *.css"] --> TSCompiler["TypeScript Compiler<br/>tsconfig.json"]
    MDXContent["MDX Content<br/>content/*/*.md"] --> NextBuild["next build<br/>package.json:7"]
    TSCompiler --> NextBuild
    
    NextBuild --> StaticGen["Static Site Generation<br/>output: 'export'"]
    NextBuild --> TailwindProc["Tailwind CSS Processing<br/>@tailwindcss/postcss"]
    NextBuild --> AssetOpt["Asset Optimization"]
    
    StaticGen --> OutDir["out/ directory<br/>Static HTML/CSS/JS"]
    TailwindProc --> OutDir
    AssetOpt --> OutDir
    
    OutDir --> PostBuild["postbuild script<br/>pagefind CLI"]
    PostBuild --> PagefindIndex["out/_pagefind/<br/>Search Index"]
```

Sources: [.github/workflows/deploy-docs.yml:29-31](), [website/package.json:7]()

### Post-Build Search Indexing

After the main build completes successfully, the `postbuild` script automatically executes as defined in [website/package.json:8]():

```json
"postbuild": "pagefind --site out --output-path out/_pagefind"
```

This script runs the Pagefind CLI tool (version `^1.4.0` from [website/package.json:55]()) which:

1. Scans all HTML files in the `out/` directory
2. Extracts content, headings, and metadata for indexing
3. Generates a search index with cross-language support
4. Outputs the index to `out/_pagefind/` directory

The `postbuild` script is a standard npm lifecycle script that runs automatically after the `build` script completes without errors. The resulting search index is deployed alongside the static site, enabling client-side search functionality without requiring a server.

Sources: [website/package.json:8](), [website/package.json:55]()

## Deployment

### GitHub Pages Deployment

The final step uses the `peaceiris/actions-gh-pages@v3` action to deploy the built site:

```yaml
- name: Deploy to GitHub Pages
  uses: peaceiris/actions-gh-pages@v3
  with:
    github_token: ${{ secrets.GITHUB_TOKEN }}
    publish_dir: ./website/out
```

The deployment process:

1. The action authenticates using `${{ secrets.GITHUB_TOKEN }}`, an automatically provided secret with repository write permissions granted by the workflow's `permissions: contents: write` declaration
2. Contents of `./website/out` (including the `_pagefind/` subdirectory) are pushed to the `gh-pages` branch
3. GitHub Pages automatically serves the updated content from the `gh-pages` branch
4. The site becomes available at `https://qwenlm.github.io/qwen-code-docs/`

The `peaceiris/actions-gh-pages@v3` action handles:
- Creating or updating the `gh-pages` branch
- Force-pushing to ensure a clean deployment
- Preserving the `.nojekyll` file to prevent Jekyll processing
- Setting appropriate commit metadata for the deployment

Sources: [.github/workflows/deploy-docs.yml:33-37]()

### Deployment URL Structure

The deployed site uses the base path `/qwen-code-docs` as configured in `next.config.mjs` through the `basePath` and `assetPrefix` settings. This ensures all internal links, assets, and routing work correctly under the GitHub Pages subdirectory structure.

Sources: [.github/workflows/deploy-docs.yml:33-37]()

## Build Artifacts

The build process generates the following artifacts in the `out/` directory:

| Artifact Type | Location | Description |
|--------------|----------|-------------|
| **HTML Pages** | `out/**/*.html` | Pre-rendered static HTML for all documentation pages and routes |
| **Static Assets** | `out/_next/static/` | Optimized JavaScript bundles, CSS files, and fonts |
| **Images** | `out/**/*.{png,jpg,svg}` | Processed image assets with optimized paths |
| **Search Index** | `out/_pagefind/` | Pagefind search index files and WASM binary |
| **Metadata** | `out/**/*.json` | Next.js page data and metadata files |
| **Font Files** | `out/qwen-code-docs/fonts/` | Monoton and Orbitron font assets |

The entire `out/` directory is self-contained and can be served by any static file server without requiring Node.js or server-side processing.

The `.gitignore` configuration in [website/.gitignore:7-8]() excludes the `_pagefind/` directory from version control since it's generated during each build.

Sources: [website/package.json:8](), [website/.gitignore:7-8]()

## Environment Requirements

### Runtime Requirements

The pipeline requires the following environment specifications:

**Node.js and npm Versions**

```json
"engines": {
  "node": ">=18.0.0",
  "npm": ">=8.0.0"
}
```

These minimum versions are enforced by npm and specified in [website/package.json:63-66](). The workflow explicitly uses Node.js 18 via [.github/workflows/deploy-docs.yml:22]().

**Runner Environment**

- **Operating System**: `ubuntu-latest` (GitHub-hosted runner)
- **Architecture**: x64 (standard GitHub Actions runner)
- **Disk Space**: Sufficient for dependencies (~500MB `node_modules`) and build output (~50-100MB)
- **Memory**: Standard GitHub Actions runner allocation (7 GB)

Sources: [website/package.json:63-66](), [.github/workflows/deploy-docs.yml:13](), [.github/workflows/deploy-docs.yml:22]()

### Permission Requirements

The workflow requires `contents: write` permission as declared in [.github/workflows/deploy-docs.yml:8-9]() to enable pushing to the `gh-pages` branch. This permission is automatically granted to the `GITHUB_TOKEN` secret when specified in the workflow file.

Sources: [.github/workflows/deploy-docs.yml:8-9]()

## Pipeline Execution Timeline

**Typical Pipeline Execution**

```mermaid
gantt
    title CI/CD Pipeline Execution Timeline
    dateFormat  s
    axisFormat %S sec
    
    section Preparation
    Checkout Repository           :checkout, 0, 10s
    Setup Node.js 18              :setup, after checkout, 15s
    
    section Build
    npm install                   :install, after setup, 120s
    next build                    :build, after install, 180s
    pagefind indexing            :pagefind, after build, 30s
    
    section Deploy
    Deploy to gh-pages           :deploy, after pagefind, 20s
```

Average execution times (varies based on cache hits and runner load):

- **Checkout**: 5-10 seconds
- **Node.js Setup**: 10-20 seconds
- **Dependency Installation**: 60-120 seconds (cached dependencies reduce this significantly)
- **Build Process**: 120-240 seconds
- **Pagefind Indexing**: 20-40 seconds
- **Deployment**: 15-30 seconds

**Total Pipeline Duration**: Approximately 4-7 minutes from push to live site.

Sources: [.github/workflows/deploy-docs.yml:1-38]()

## Workflow Reliability and Error Handling

The workflow executes steps sequentially, and any step failure causes the entire workflow to fail and halt. This prevents deployment of broken builds. Key failure points:

1. **Dependency Installation Failures**: Missing or incompatible packages
2. **TypeScript Compilation Errors**: Type errors or syntax issues
3. **Next.js Build Failures**: Invalid MDX content, missing files, or routing errors
4. **Pagefind Errors**: Malformed HTML or indexing issues
5. **Deployment Failures**: Permission issues or branch conflicts

Failed workflows are reported in the GitHub Actions UI with logs for debugging. The `gh-pages` branch retains the last successful deployment until a new successful build completes.

Sources: [.github/workflows/deploy-docs.yml:1-38]()

---

# Page: Asset Management

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [translator/nextra-template/next.config.mjs](translator/nextra-template/next.config.mjs)
- [website/next.config.mjs](website/next.config.mjs)
- [website/public/fonts/Monoton/Monoton-Regular.ttf](website/public/fonts/Monoton/Monoton-Regular.ttf)
- [website/public/fonts/Monoton/OFL.txt](website/public/fonts/Monoton/OFL.txt)
- [website/public/fonts/Orbitron/static/Orbitron-Regular.ttf](website/public/fonts/Orbitron/static/Orbitron-Regular.ttf)
- [website/public/fonts/Orbitron/static/Orbitron-SemiBold.ttf](website/public/fonts/Orbitron/static/Orbitron-SemiBold.ttf)

</details>



## Purpose and Scope

This document explains how static assets (fonts, images, and other public files) are managed, processed, and served in the Qwen Code documentation website. It covers the asset prefix configuration required for GitHub Pages deployment, environment-aware path handling, and the build-time processing pipeline.

For detailed information about specific font files and their licenses, see [Font Assets](#7). For the overall build pipeline, see [Build and Deployment](#6). For font loading mechanisms in the browser, see [Font Loading System](#3.2).

## Asset Directory Structure

Static assets are organized in the `public/` directory following Next.js conventions. This directory is served at the root path in production.

```mermaid
graph TB
    Public["public/ directory"]
    Fonts["fonts/"]
    Monoton["Monoton/"]
    Orbitron["Orbitron/"]
    MonotonTTF["Monoton-Regular.ttf"]
    MonotonLicense["OFL.txt"]
    OrbitronStatic["static/"]
    OrbitronTTF["Orbitron-Regular.ttf"]
    
    Public --> Fonts
    Fonts --> Monoton
    Fonts --> Orbitron
    Monoton --> MonotonTTF
    Monoton --> MonotonLicense
    Orbitron --> OrbitronStatic
    OrbitronStatic --> OrbitronTTF
```

**Sources:** [website/public/fonts/Monoton/Monoton-Regular.ttf:1](), [website/public/fonts/Monoton/OFL.txt:1](), [website/public/fonts/Orbitron/static/Orbitron-Regular.ttf:1]()

## Asset Prefix Configuration

The system uses an asset prefix to ensure assets are correctly served when deployed to GitHub Pages at a non-root path. The configuration dynamically sets the prefix based on the deployment environment.

```mermaid
graph LR
    NodeEnv["process.env.NODE_ENV"]
    IsProduction{"isProduction?"}
    ProdPrefix["assetPrefix = '/qwen-code-docs'"]
    DevPrefix["assetPrefix = ''"]
    NextConfig["next.config.mjs<br/>basePath & assetPrefix"]
    Deployment["GitHub Pages<br/>qwenlm.github.io/qwen-code-docs"]
    
    NodeEnv --> IsProduction
    IsProduction -->|"production"| ProdPrefix
    IsProduction -->|"development"| DevPrefix
    ProdPrefix --> NextConfig
    DevPrefix --> NextConfig
    NextConfig --> Deployment
```

### Configuration Implementation

The asset prefix is determined at build time in the Next.js configuration:

| Configuration Key | Value (Production) | Value (Development) | Purpose |
|------------------|-------------------|---------------------|---------|
| `assetPrefix` | `/qwen-code-docs` | `""` (empty) | Prefixes all asset URLs |
| `basePath` | `/qwen-code-docs` | `""` (empty) | Base path for routing |

[website/next.config.mjs:12-18]() implements this logic:

```typescript
const isProduction = process.env.NODE_ENV === "production";
const assetPrefix = isProduction ? "/qwen-code-docs" : "";

export default withNextra({
  reactStrictMode: true,
  basePath: assetPrefix,
  assetPrefix: assetPrefix,
  // ...
});
```

**Sources:** [website/next.config.mjs:12-18]()

## Environment-Aware Asset Path Resolution

The system employs different strategies for resolving asset paths depending on the environment:

```mermaid
graph TB
    AssetRequest["Asset Request"]
    EnvCheck{"Environment"}
    DevPath["Development:<br/>/fonts/Monoton/Monoton-Regular.ttf"]
    ProdPath["Production:<br/>/qwen-code-docs/fonts/Monoton/Monoton-Regular.ttf"]
    DevServer["Next.js Dev Server<br/>localhost:3000"]
    GHPages["GitHub Pages<br/>qwenlm.github.io/qwen-code-docs"]
    
    AssetRequest --> EnvCheck
    EnvCheck -->|"development"| DevPath
    EnvCheck -->|"production"| ProdPath
    DevPath --> DevServer
    ProdPath --> GHPages
```

### FontLoader Component Integration

The `FontLoader` component uses environment detection to construct proper font URLs. While the implementation details are covered in [Font Loading System](#3.2), it relies on the asset prefix configuration established here:

- **Development**: Fonts loaded from `/fonts/...`
- **Production**: Fonts loaded from `/qwen-code-docs/fonts/...`

**Sources:** [website/next.config.mjs:12-18]()

## Image Optimization Configuration

The system disables Next.js's automatic image optimization to ensure compatibility with static site generation and GitHub Pages deployment.

```mermaid
graph LR
    ImageConfig["next.config.mjs<br/>images configuration"]
    Unoptimized["unoptimized: true"]
    StaticExport["output: 'export'"]
    ImageHandling["Raw image files<br/>copied to _next/static"]
    
    ImageConfig --> Unoptimized
    ImageConfig --> StaticExport
    Unoptimized --> ImageHandling
    StaticExport --> ImageHandling
```

[website/next.config.mjs:28-30]() configures image handling:

```typescript
images: {
  unoptimized: true, // mandatory, otherwise won't export
}
```

This setting is **mandatory** for static site generation (`output: "export"`). Without it, Next.js would attempt to use its Image Optimization API, which requires a Node.js server and is incompatible with static hosting.

**Sources:** [website/next.config.mjs:26-30]()

## Build-Time Asset Processing Pipeline

During the build process, assets undergo several transformations before deployment:

```mermaid
graph TB
    Source["Source Assets<br/>public/fonts/*"]
    NextBuild["next build<br/>Static Site Generation"]
    OutDir["out/ directory"]
    FontsCopy["Fonts copied to<br/>out/fonts/"]
    AssetPrefix["URLs prefixed with<br/>/qwen-code-docs"]
    HTMLRewrite["HTML files rewritten<br/>with asset prefix"]
    Deploy["Deploy to GitHub Pages"]
    
    Source --> NextBuild
    NextBuild --> OutDir
    NextBuild --> FontsCopy
    NextBuild --> AssetPrefix
    NextBuild --> HTMLRewrite
    OutDir --> Deploy
    FontsCopy --> Deploy
    AssetPrefix --> HTMLRewrite
```

### Build Process Steps

1. **Asset Collection**: Next.js identifies all files in `public/`
2. **Path Rewriting**: All asset references in HTML/CSS/JS are prefixed with `assetPrefix`
3. **Static Copy**: Font files and other assets are copied to `out/` directory
4. **URL Generation**: Asset URLs are generated with the configured prefix

**Sources:** [website/next.config.mjs:12-30]()

## Configuration Template Pattern

The codebase includes a template configuration for multi-repository deployments that demonstrates a more modular approach to asset prefix management:

[translator/nextra-template/next.config.mjs:1-13]() shows:

```typescript
import nextra from "nextra";
import { getAssetPrefix, locales } from "./asset-prefix.mjs";

const withNextra = nextra({
  // ... nextra config
});

const assetPrefix = getAssetPrefix();

export default withNextra({
  basePath: assetPrefix,
  assetPrefix: assetPrefix,
  // ...
});
```

This pattern extracts the asset prefix logic into a separate `asset-prefix.mjs` module, allowing for more flexible configuration across different deployment targets. The main website implementation uses a simpler inline approach suitable for a single deployment target.

**Sources:** [translator/nextra-template/next.config.mjs:1-13]()

## Asset URL Resolution Matrix

The following table shows how asset URLs are resolved in different contexts:

| Context | Asset Path | Development URL | Production URL |
|---------|-----------|----------------|---------------|
| Font File | `/fonts/Monoton/Monoton-Regular.ttf` | `http://localhost:3000/fonts/...` | `https://qwenlm.github.io/qwen-code-docs/fonts/...` |
| Font License | `/fonts/Monoton/OFL.txt` | `http://localhost:3000/fonts/...` | `https://qwenlm.github.io/qwen-code-docs/fonts/...` |
| Image File | `/images/example.png` | `http://localhost:3000/images/...` | `https://qwenlm.github.io/qwen-code-docs/images/...` |

## Key Configuration Parameters

| Parameter | Location | Value | Purpose |
|-----------|----------|-------|---------|
| `output` | [website/next.config.mjs:26]() | `"export"` | Enables static site generation |
| `basePath` | [website/next.config.mjs:17]() | `assetPrefix` | Sets base path for routing |
| `assetPrefix` | [website/next.config.mjs:18]() | `/qwen-code-docs` (prod) | Prefixes all asset URLs |
| `images.unoptimized` | [website/next.config.mjs:29]() | `true` | Disables image optimization |
| `trailingSlash` | [website/next.config.mjs:27]() | `true` | Adds trailing slashes to URLs |

**Sources:** [website/next.config.mjs:15-31]()

## Integration with Other Systems

Asset management integrates with several other subsystems:

- **Font Loading System** ([#3.2](#3.2)): Uses asset prefix for dynamic font injection
- **GitHub Actions Deployment** ([#6.3](#6.3)): Deploys assets to GitHub Pages with correct paths
- **Next.js Configuration** ([#6.1](#6.1)): Provides the foundation for asset handling
- **MDX Components** ([#5.4](#5.4)): CustomImg component uses environment-aware paths

**Sources:** [website/next.config.mjs:1-31]()

---

# Page: Font Assets

# Font Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/public/fonts/Monoton/Monoton-Regular.ttf](website/public/fonts/Monoton/Monoton-Regular.ttf)
- [website/public/fonts/Monoton/OFL.txt](website/public/fonts/Monoton/OFL.txt)
- [website/public/fonts/Orbitron/OFL.txt](website/public/fonts/Orbitron/OFL.txt)
- [website/public/fonts/Orbitron/Orbitron-VariableFont_wght.ttf](website/public/fonts/Orbitron/Orbitron-VariableFont_wght.ttf)
- [website/public/fonts/Orbitron/README.txt](website/public/fonts/Orbitron/README.txt)

</details>



This document catalogs the font files included in the Qwen Code documentation website repository. These static font assets are stored in the `website/public/fonts/` directory and are loaded dynamically by the `FontLoader` component at runtime. For information about the font loading mechanism and how these files are injected into the page, see [Font Loading System](#3.2).

The project includes two primary display typefaces:
- **Orbitron**: A geometric sans-serif font with variable weight support
- **Monoton**: A retro display font with inline styling

These fonts complement the code-focused typefaces (JetBrains Mono and Fira Code) imported via Google Fonts, providing distinctive branding for the documentation site.

---

## Font Asset Directory Structure

The following diagram illustrates the organization of font files within the repository:

```mermaid
graph TD
    PublicFonts["website/public/fonts/"]
    
    OrbitronDir["Orbitron/"]
    MonotonDir["Monoton/"]
    
    OrbitronVar["Orbitron-VariableFont_wght.ttf"]
    OrbitronStatic["static/"]
    OrbitronLicense["OFL.txt"]
    OrbitronReadme["README.txt"]
    
    OrbitronReg["Orbitron-Regular.ttf"]
    OrbitronMed["Orbitron-Medium.ttf"]
    OrbitronSemi["Orbitron-SemiBold.ttf"]
    OrbitronBold["Orbitron-Bold.ttf"]
    OrbitronExtra["Orbitron-ExtraBold.ttf"]
    OrbitronBlack["Orbitron-Black.ttf"]
    
    MonotonFont["Monoton-Regular.ttf"]
    MonotonLicense["OFL.txt"]
    
    PublicFonts --> OrbitronDir
    PublicFonts --> MonotonDir
    
    OrbitronDir --> OrbitronVar
    OrbitronDir --> OrbitronStatic
    OrbitronDir --> OrbitronLicense
    OrbitronDir --> OrbitronReadme
    
    OrbitronStatic --> OrbitronReg
    OrbitronStatic --> OrbitronMed
    OrbitronStatic --> OrbitronSemi
    OrbitronStatic --> OrbitronBold
    OrbitronStatic --> OrbitronExtra
    OrbitronStatic --> OrbitronBlack
    
    MonotonDir --> MonotonFont
    MonotonDir --> MonotonLicense
```

**Sources:** [website/public/fonts/Orbitron/README.txt:1-69](), [website/public/fonts/Monoton/OFL.txt:1-95](), [website/public/fonts/Orbitron/OFL.txt:1-94]()

---

## Font Asset Overview

| Font Family | Format | Weights Available | Variable Font | File Size Type | Primary Use |
|-------------|--------|-------------------|---------------|----------------|-------------|
| Orbitron | TrueType (.ttf) | Regular, Medium, SemiBold, Bold, ExtraBold, Black | Yes | Variable + 6 static | UI elements, headings |
| Monoton | TrueType (.ttf) | Regular only | No | Static | Display/decorative text |

Both font families are licensed under the **SIL Open Font License (OFL) Version 1.1**, which permits free use, modification, and distribution with proper attribution.

**Sources:** [website/public/fonts/Orbitron/README.txt:1-14](), [website/public/fonts/Monoton/OFL.txt:1-10]()

---

## Font Loading Integration

The following diagram shows how these static font assets integrate with the dynamic font loading system:

```mermaid
graph LR
    FontAssets["Font Assets<br/>/public/fonts/"]
    FontLoader["FontLoader Component<br/>website/app/components/FontLoader.tsx"]
    AssetPath["Asset Path Resolution<br/>basePath detection"]
    
    OrbitronFiles["Orbitron-VariableFont_wght.ttf<br/>+ static/*.ttf"]
    MonotonFiles["Monoton-Regular.ttf"]
    
    ClientInjection["Client-side @font-face injection"]
    Browser["Browser Font Rendering"]
    
    FontAssets --> OrbitronFiles
    FontAssets --> MonotonFiles
    
    OrbitronFiles --> AssetPath
    MonotonFiles --> AssetPath
    
    AssetPath --> FontLoader
    FontLoader --> ClientInjection
    ClientInjection --> Browser
    
    EnvCheck["NODE_ENV check<br/>production vs development"]
    BasePath["/qwen-code-docs (production)<br/>vs / (development)"]
    
    FontLoader --> EnvCheck
    EnvCheck --> BasePath
    BasePath --> AssetPath
```

The `FontLoader` component constructs font file URLs by detecting the environment and prepending the appropriate base path (`/qwen-code-docs` for GitHub Pages deployment). It then injects `@font-face` rules referencing these font files into the document head.

**Sources:** [website/public/fonts/Orbitron/README.txt:9-10](), [website/public/fonts/Monoton/Monoton-Regular.ttf:1]() (binary reference)

---

## License Compliance

Both font families are distributed under the **SIL Open Font License (OFL) Version 1.1**, which requires the following:

### Key License Requirements

| Requirement | Details |
|-------------|---------|
| **Attribution** | Copyright notices must be preserved |
| **Reserved Font Names** | "Orbitron" and "Monoton" cannot be used for derivative works without permission |
| **Distribution** | Font software must remain under OFL; cannot be sold standalone |
| **Modification** | Modifications are permitted but must include original copyright notice |
| **No Warranty** | Fonts provided "AS IS" without warranties |

### Copyright Attributions

- **Orbitron**: Copyright 2018 The Orbitron Project Authors (https://github.com/theleagueof/orbitron)
- **Monoton**: Copyright (c) 2011 by vernon adams (vern@newtypography.co.uk)

The full license text is available in the `OFL.txt` files within each font directory.

**Sources:** [website/public/fonts/Orbitron/OFL.txt:1-94](), [website/public/fonts/Monoton/OFL.txt:1-95]()

---

## Font Technical Specifications

### File Format Details

Both font families use the **TrueType (.ttf)** format, which provides:
- Cross-platform compatibility (Windows, macOS, Linux)
- Support for web font usage via `@font-face`
- Scalability without quality loss (vector-based)
- Hinting for optimal screen rendering

### Orbitron Variable Font Axis

The Orbitron variable font includes a single axis:

| Axis | Code | Range | Description |
|------|------|-------|-------------|
| Weight | `wght` | 400-900 | Interpolates between Regular (400) and Black (900) |

This variable font file (`Orbitron-VariableFont_wght.ttf`) allows selecting any weight value within the range, not just the predefined static weights. Applications that support variable fonts can access intermediate weight values (e.g., 450, 575, 725).

**Sources:** [website/public/fonts/Orbitron/README.txt:1-14]()

---

## Static Font Weight Mapping

For applications that do not support variable fonts, Orbitron provides six static font files:

| Static File | CSS font-weight | Numeric Weight | Use Case |
|-------------|-----------------|----------------|----------|
| Orbitron-Regular.ttf | normal | 400 | Body text, default UI |
| Orbitron-Medium.ttf | 500 | 500 | Emphasized text |
| Orbitron-SemiBold.ttf | 600 | 600 | Subheadings |
| Orbitron-Bold.ttf | bold | 700 | Headings, strong emphasis |
| Orbitron-ExtraBold.ttf | 800 | 800 | Large headings |
| Orbitron-Black.ttf | 900 | 900 | Display text, hero sections |

The Monoton font provides only a single weight (Regular), suitable for its decorative display purpose.

**Sources:** [website/public/fonts/Orbitron/README.txt:15-20]()

---

## Browser Support Considerations

### Variable Font Support

The Orbitron variable font is supported in:
- Chrome 62+
- Firefox 62+
- Safari 11+
- Edge 17+

For older browsers, the static font files serve as fallbacks. The `FontLoader` component does not include explicit fallback logic; it relies on the browser's native font handling to use available formats.

### Font Loading Strategy

The font files are loaded asynchronously after page hydration to avoid blocking initial page render. The `FontLoader` component injects fonts client-side using a `useEffect` hook, ensuring they are available for dynamic content without impacting First Contentful Paint (FCP) metrics.

**Sources:** [website/public/fonts/Orbitron/README.txt:12-14](), [website/public/fonts/Orbitron/README.txt:30-46]()

---

## Usage in Codebase

These font assets are referenced by the `FontLoader` component, which constructs `@font-face` declarations dynamically. The component builds font URLs by:

1. Detecting the environment (`NODE_ENV`)
2. Setting the base path (`/qwen-code-docs` for production, `/` for development)
3. Constructing full paths to font files (e.g., `${basePath}/fonts/Orbitron/Orbitron-VariableFont_wght.ttf`)
4. Injecting `<style>` elements with `@font-face` rules into the document head

This approach allows the fonts to be served as static assets by GitHub Pages while maintaining proper paths in both development and production environments.

**Sources:** [website/public/fonts/Orbitron/README.txt:1-14](), [website/public/fonts/Monoton/OFL.txt:1-2]()

---

# Page: Orbitron Font Family

# Orbitron Font Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/public/fonts/Orbitron/OFL.txt](website/public/fonts/Orbitron/OFL.txt)
- [website/public/fonts/Orbitron/Orbitron-VariableFont_wght.ttf](website/public/fonts/Orbitron/Orbitron-VariableFont_wght.ttf)
- [website/public/fonts/Orbitron/README.txt](website/public/fonts/Orbitron/README.txt)
- [website/public/fonts/Orbitron/static/Orbitron-Black.ttf](website/public/fonts/Orbitron/static/Orbitron-Black.ttf)
- [website/public/fonts/Orbitron/static/Orbitron-Bold.ttf](website/public/fonts/Orbitron/static/Orbitron-Bold.ttf)
- [website/public/fonts/Orbitron/static/Orbitron-ExtraBold.ttf](website/public/fonts/Orbitron/static/Orbitron-ExtraBold.ttf)
- [website/public/fonts/Orbitron/static/Orbitron-Medium.ttf](website/public/fonts/Orbitron/static/Orbitron-Medium.ttf)
- [website/public/fonts/Orbitron/static/Orbitron-Regular.ttf](website/public/fonts/Orbitron/static/Orbitron-Regular.ttf)
- [website/public/fonts/Orbitron/static/Orbitron-SemiBold.ttf](website/public/fonts/Orbitron/static/Orbitron-SemiBold.ttf)

</details>



## Purpose

This page documents the Orbitron font family assets used in the Qwen Code documentation website. Orbitron is a geometric sans-serif typeface used for UI elements and headings, providing a modern, technical aesthetic. This documentation covers the font files, weights, licensing, and integration with the font loading system.

For information about the dynamic font loading mechanism, see [Font Loading System](#3.2). For the Monoton display font, see [Monoton Font](#7.2).

## Font Family Overview

Orbitron is provided in two formats: a single variable font file and individual static font files for specific weights. The variable font offers flexible weight interpolation, while static fonts provide compatibility with older systems.

### Font Formats

```mermaid
graph TB
    subgraph "Orbitron Font Assets"
        Variable["Orbitron-VariableFont_wght.ttf<br/>Variable Font (400-900)"]
        
        subgraph "Static Fonts"
            Regular["Orbitron-Regular.ttf<br/>Weight: 400"]
            Medium["Orbitron-Medium.ttf<br/>Weight: 500"]
            SemiBold["Orbitron-SemiBold.ttf<br/>Weight: 600"]
            Bold["Orbitron-Bold.ttf<br/>Weight: 700"]
            ExtraBold["Orbitron-ExtraBold.ttf<br/>Weight: 800"]
            Black["Orbitron-Black.ttf<br/>Weight: 900"]
        end
    end
    
    Variable -.->|"Contains all weights"| Regular
    Variable -.->|"Contains all weights"| Medium
    Variable -.->|"Contains all weights"| SemiBold
    Variable -.->|"Contains all weights"| Bold
    Variable -.->|"Contains all weights"| ExtraBold
    Variable -.->|"Contains all weights"| Black
```

Sources: [website/public/fonts/Orbitron/README.txt:1-21]()

### Available Weights

| Weight Name | Weight Value | File Name | Usage |
|-------------|--------------|-----------|-------|
| Regular | 400 | `Orbitron-Regular.ttf` | Body text, default UI elements |
| Medium | 500 | `Orbitron-Medium.ttf` | Emphasized UI elements |
| SemiBold | 600 | `Orbitron-SemiBold.ttf` | Sub-headings, navigation |
| Bold | 700 | `Orbitron-Bold.ttf` | Headings, buttons |
| ExtraBold | 800 | `Orbitron-ExtraBold.ttf` | Strong emphasis |
| Black | 900 | `Orbitron-Black.ttf` | Hero text, heavy emphasis |

Sources: [website/public/fonts/Orbitron/README.txt:14-20]()

## File Structure

All Orbitron font files are located in the `website/public/fonts/Orbitron/` directory:

```mermaid
graph LR
    Root["website/public/fonts/Orbitron/"]
    
    Root --> VariableFont["Orbitron-VariableFont_wght.ttf"]
    Root --> StaticDir["static/"]
    Root --> License["OFL.txt"]
    Root --> Readme["README.txt"]
    
    StaticDir --> Static1["Orbitron-Regular.ttf"]
    StaticDir --> Static2["Orbitron-Medium.ttf"]
    StaticDir --> Static3["Orbitron-SemiBold.ttf"]
    StaticDir --> Static4["Orbitron-Bold.ttf"]
    StaticDir --> Static5["Orbitron-ExtraBold.ttf"]
    StaticDir --> Static6["Orbitron-Black.ttf"]
```

Sources: [website/public/fonts/Orbitron/Orbitron-VariableFont_wght.ttf:1](), [website/public/fonts/Orbitron/static/Orbitron-Regular.ttf:1](), [website/public/fonts/Orbitron/static/Orbitron-SemiBold.ttf:1](), [website/public/fonts/Orbitron/static/Orbitron-Black.ttf:1](), [website/public/fonts/Orbitron/static/Orbitron-Bold.ttf:1]()

## Variable Font Technology

The variable font file `Orbitron-VariableFont_wght.ttf` contains a single `wght` (weight) axis that allows continuous interpolation between weight values.

### Weight Axis Specification

```mermaid
graph LR
    Min["wght: 400<br/>(Regular)"] --> Mid1["wght: 500<br/>(Medium)"]
    Mid1 --> Mid2["wght: 600<br/>(SemiBold)"]
    Mid2 --> Mid3["wght: 700<br/>(Bold)"]
    Mid3 --> Mid4["wght: 800<br/>(ExtraBold)"]
    Mid4 --> Max["wght: 900<br/>(Black)"]
    
    style Min fill:#f9f9f9
    style Max fill:#f9f9f9
```

The variable font allows any weight value between 400 and 900, enabling smooth weight transitions and precise typographic control.

Sources: [website/public/fonts/Orbitron/README.txt:6-10]()

## Font Integration with FontLoader

Orbitron fonts are dynamically loaded by the `FontLoader` component using client-side CSS injection. The component generates `@font-face` rules with environment-aware asset paths.

```mermaid
graph TB
    FontLoader["FontLoader Component<br/>website/app/components/FontLoader.tsx"]
    
    FontLoader -->|"Generates @font-face for"| OrbitronVariable["font-family: 'Orbitron'<br/>src: Orbitron-VariableFont_wght.ttf"]
    
    FontLoader -->|"Injects CSS with"| AssetPath["Asset Path Logic"]
    
    AssetPath -->|"Production"| ProdPath["/qwen-code-docs/fonts/Orbitron/"]
    AssetPath -->|"Development"| DevPath["/fonts/Orbitron/"]
    
    OrbitronVariable -->|"Used in"| UIElements["UI Components<br/>Navigation, Buttons, Text"]
    
    subgraph "Static Font Fallbacks"
        OrbitronVariable -.->|"Contains"| Weight400["Weight 400-900"]
    end
```

The variable font is loaded as a single family with a weight range, allowing the browser to interpolate any intermediate weight value.

Sources: [website/public/fonts/Orbitron/Orbitron-VariableFont_wght.ttf:1](), [website/public/fonts/Orbitron/README.txt:1-10]()

## Font-Face Declaration Format

The `FontLoader` component generates CSS for Orbitron with the following structure:

```css
@font-face {
  font-family: 'Orbitron';
  src: url('/qwen-code-docs/fonts/Orbitron/Orbitron-VariableFont_wght.ttf') format('truetype');
  font-weight: 400 900;
  font-style: normal;
  font-display: swap;
}
```

The `font-weight: 400 900` descriptor indicates the variable font supports all weights in this range.

Sources: [website/public/fonts/Orbitron/README.txt:6-13]()

## Licensing

### SIL Open Font License 1.1

Orbitron is licensed under the **SIL Open Font License, Version 1.1**, which permits:

- **Free use** in personal and commercial projects
- **Modification and redistribution** with the same license
- **Bundling** with software products
- **Embedding** in documents and websites

#### Key License Terms

| Permission | Allowed | Restrictions |
|------------|---------|--------------|
| Use in products | ✓ Yes | Cannot sell font files alone |
| Modification | ✓ Yes | Must retain OFL license |
| Redistribution | ✓ Yes | Must include copyright notice |
| Reserved Font Name | N/A | "Orbitron" is reserved |

#### Copyright Information

```
Copyright 2018 The Orbitron Project Authors
(https://github.com/theleagueof/orbitron)
with Reserved Font Name: "Orbitron"
```

Sources: [website/public/fonts/Orbitron/OFL.txt:1-6]()

### License Requirements

The full license text must be included when redistributing Orbitron fonts. Key requirements include:

1. **Attribution**: Copyright notice must be retained
2. **License Preservation**: Font Software must remain under OFL 1.1
3. **Reserved Name**: Modified versions cannot use "Orbitron" name without permission
4. **No Warranty**: Font is provided "AS IS" without warranty

Sources: [website/public/fonts/Orbitron/OFL.txt:47-78]()

## Font Metadata

### Technical Specifications

The font files contain the following metadata embedded in their TTF format:

| Attribute | Value |
|-----------|-------|
| Font Family | Orbitron |
| Version | 2.001 |
| Copyright | Copyright 2018 The Orbitron Project Authors |
| Designer | Matt McInerney |
| Foundry | The League of Moveable Type |
| License URL | http://scripts.sil.org/OFL |
| Format | TrueType (.ttf) |

Sources: [website/public/fonts/Orbitron/static/Orbitron-Regular.ttf:28-29](), [website/public/fonts/Orbitron/OFL.txt:1]()

## Browser Compatibility

### Variable Font Support

```mermaid
graph TB
    VariableFont["Orbitron-VariableFont_wght.ttf"]
    
    VariableFont -->|"Supported by"| Modern["Modern Browsers"]
    VariableFont -->|"Fallback for"| Legacy["Older Browsers"]
    
    Modern -->|"Chrome 62+"| Chrome["Variable font features"]
    Modern -->|"Firefox 62+"| Firefox["Variable font features"]
    Modern -->|"Safari 11+"| Safari["Variable font features"]
    Modern -->|"Edge 17+"| Edge["Variable font features"]
    
    Legacy -->|"Use static fonts"| StaticFallback["Orbitron-Regular.ttf<br/>Orbitron-Bold.ttf<br/>etc."]
```

For browsers without variable font support, the application can fall back to static font files by specifying specific weight values in CSS.

Sources: [website/public/fonts/Orbitron/README.txt:12-14](), [website/public/fonts/Orbitron/README.txt:30-46]()

## Static Font Usage

When variable fonts are not supported, individual static font files can be loaded:

| Weight | File | CSS Declaration |
|--------|------|-----------------|
| 400 | `Orbitron-Regular.ttf` | `font-weight: 400;` |
| 500 | `Orbitron-Medium.ttf` | `font-weight: 500;` |
| 600 | `Orbitron-SemiBold.ttf` | `font-weight: 600;` |
| 700 | `Orbitron-Bold.ttf` | `font-weight: 700;` |
| 800 | `Orbitron-ExtraBold.ttf` | `font-weight: 800;` |
| 900 | `Orbitron-Black.ttf` | `font-weight: 900;` |

Each static font file is optimized for its specific weight and provides consistent rendering across all platforms.

Sources: [website/public/fonts/Orbitron/README.txt:14-20]()

## Asset Path Resolution

The font files are served from the static assets directory with environment-specific paths:

```mermaid
graph LR
    Request["Font Request"]
    
    Request -->|"In Production"| Production["basePath: /qwen-code-docs"]
    Request -->|"In Development"| Development["basePath: /"]
    
    Production --> ProdURL["/qwen-code-docs/fonts/Orbitron/Orbitron-VariableFont_wght.ttf"]
    Development --> DevURL["/fonts/Orbitron/Orbitron-VariableFont_wght.ttf"]
    
    ProdURL --> GHPages["GitHub Pages<br/>Static Serving"]
    DevURL --> NextDev["Next.js Dev Server<br/>public/ directory"]
```

The `FontLoader` component uses `process.env.NODE_ENV` to determine the correct base path for font assets.

Sources: [website/public/fonts/Orbitron/Orbitron-VariableFont_wght.ttf:1]()

## Design Characteristics

Orbitron is a geometric sans-serif typeface with the following design features:

- **Geometric Construction**: Based on circular and rectangular shapes
- **Technical Aesthetic**: Modern, futuristic appearance suitable for tech documentation
- **High Legibility**: Clear distinction between characters
- **Wide Weight Range**: Supports weights from Regular (400) to Black (900)
- **OpenType Features**: Includes alternate characters and stylistic sets

These characteristics make Orbitron particularly suitable for technical documentation, UI elements, and digital interfaces.

Sources: [website/public/fonts/Orbitron/static/Orbitron-Regular.ttf:28-32](), [website/public/fonts/Orbitron/OFL.txt:1]()

## OpenType Features

The Orbitron font files include several OpenType features visible in the font metadata:

| Feature Tag | Description |
|-------------|-------------|
| `aalt` | Access All Alternates |
| `salt` | Stylistic Alternates |
| `smcp` | Small Capitals |
| `ss01` | Stylistic Set 1 |
| `ss02` | Stylistic Set 2 |
| `ss03` | Stylistic Set 3 |

These features provide alternate character forms for advanced typography.

Sources: [website/public/fonts/Orbitron/static/Orbitron-Regular.ttf:20-26]()

## File Sizes

Approximate file sizes for the font assets:

| File | Size Category | Use Case |
|------|---------------|----------|
| `Orbitron-VariableFont_wght.ttf` | ~115 KB | Single file for all weights |
| `Orbitron-Regular.ttf` | ~48 KB | Regular weight only |
| `Orbitron-SemiBold.ttf` | ~48 KB | SemiBold weight only |
| `Orbitron-Bold.ttf` | ~48 KB | Bold weight only |
| `Orbitron-Black.ttf` | ~43 KB | Black weight only |

The variable font provides better performance when multiple weights are needed, as it requires only one HTTP request instead of multiple static font downloads.

Sources: [website/public/fonts/Orbitron/Orbitron-VariableFont_wght.ttf:1](), [website/public/fonts/Orbitron/static/Orbitron-Regular.ttf:1](), [website/public/fonts/Orbitron/static/Orbitron-SemiBold.ttf:1](), [website/public/fonts/Orbitron/static/Orbitron-Bold.ttf:1](), [website/public/fonts/Orbitron/static/Orbitron-Black.ttf:1]()

---

# Page: Monoton Font

# Monoton Font

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/public/fonts/Monoton/Monoton-Regular.ttf](website/public/fonts/Monoton/Monoton-Regular.ttf)
- [website/public/fonts/Monoton/OFL.txt](website/public/fonts/Monoton/OFL.txt)

</details>



This document describes the Monoton display font used in the Qwen Code documentation website. For information about the Orbitron font family, see [Orbitron Font Family](#7.1). For details on the dynamic font loading mechanism, see [Font Loading System](#3.2).

## Overview

Monoton is a display typeface used for decorative text elements in the website. It is a single-weight, regular-style font designed by vernon adams in 2011. The font provides a distinctive geometric aesthetic suitable for headers and branding elements.

**Key Characteristics:**
- **Type**: Display font (decorative, non-text)
- **Designer**: vernon adams
- **Year**: 2011
- **Version**: 1.000
- **Weight**: Regular only
- **Format**: TrueType Font (TTF)
- **License**: SIL Open Font License, Version 1.1

## Font File Location

```
website/public/fonts/Monoton/
├── Monoton-Regular.ttf    # Font file (binary TTF)
└── OFL.txt                # License file
```

**Sources:** [website/public/fonts/Monoton/Monoton-Regular.ttf](), [website/public/fonts/Monoton/OFL.txt]()

## Font Integration Architecture

The Monoton font is loaded dynamically on the client side through the `FontLoader` component, which uses `useEffect` to inject `@font-face` rules into the document.

```mermaid
graph TB
    subgraph "Runtime Environment"
        EnvDetect["process.env.NODE_ENV"]
    end
    
    subgraph "Font Loading Component"
        FontLoader["FontLoader Component<br/>app/FontLoader.tsx"]
        UseEffect["useEffect Hook"]
        FontFaceInjection["@font-face Rule Injection"]
    end
    
    subgraph "Font Asset"
        MonotonTTF["Monoton-Regular.ttf<br/>public/fonts/Monoton/"]
    end
    
    subgraph "Asset Path Resolution"
        DevPath["Development:<br/>/fonts/Monoton/Monoton-Regular.ttf"]
        ProdPath["Production:<br/>/qwen-code-docs/fonts/Monoton/Monoton-Regular.ttf"]
    end
    
    subgraph "DOM"
        StyleElement["<style> element<br/>injected into document.head"]
        CSSRule["@font-face { font-family: 'Monoton'; }"]
    end
    
    EnvDetect -->|"development"| DevPath
    EnvDetect -->|"production"| ProdPath
    
    FontLoader --> UseEffect
    UseEffect --> FontFaceInjection
    
    DevPath --> FontFaceInjection
    ProdPath --> FontFaceInjection
    MonotonTTF -.->|"serves"| DevPath
    MonotonTTF -.->|"serves"| ProdPath
    
    FontFaceInjection --> StyleElement
    StyleElement --> CSSRule
    
    style FontLoader fill:#f9f9f9
    style MonotonTTF fill:#f9f9f9
```

**Title:** Monoton Font Loading Flow

**Sources:** [website/app/FontLoader.tsx]() (referenced in context)

## Font Specification

### Font Metadata

| Property | Value |
|----------|-------|
| **Font Family** | Monoton |
| **Full Name** | Monoton-Regular |
| **PostScript Name** | Monoton-Regular |
| **Version** | Version 1.000 |
| **Creation Tool** | FontForge 2.0 |
| **Creation Date** | 19-8-2011 |
| **Format** | TrueType Font (TTF) |
| **File Size** | ~30KB (binary data) |

**Sources:** [website/public/fonts/Monoton/Monoton-Regular.ttf:10]()

### Character Set

The Monoton font includes support for:
- Basic Latin characters (A-Z, a-z, 0-9)
- Extended Latin characters with diacritics (Ā, Ă, Ą, Ć, etc.)
- Special characters and punctuation
- Mathematical symbols (², ³, µ, ¹)
- Currency symbols (Euro)
- Ligatures (fi, fl)

**Sources:** [website/public/fonts/Monoton/Monoton-Regular.ttf:20-28]()

## Licensing

### SIL Open Font License (OFL) Version 1.1

Monoton is licensed under the SIL Open Font License, Version 1.1. This is a permissive license that allows:

**Permitted Uses:**
- Use, study, copy, merge, embed, modify, redistribute
- Bundle with any software
- Sell software that includes the font
- Create modified versions

**Restrictions:**
1. The font cannot be sold by itself
2. The Reserved Font Name "Monoton" cannot be used in modified versions without permission
3. Modified versions must remain under the OFL license
4. Copyright holder's name cannot be used for promotion without permission

**Key License Terms:**

| Aspect | Requirement |
|--------|-------------|
| **Distribution** | Must include copyright notice and license |
| **Modification** | Allowed, but must retain OFL license |
| **Reserved Name** | "Monoton" - requires permission for modified versions |
| **Commercial Use** | Allowed when bundled with software |
| **Standalone Sale** | Not allowed |

**Sources:** [website/public/fonts/Monoton/OFL.txt:1-94]()

### Copyright Information

```
Copyright (c) 2011 by vernon adams (vern@newtypography.co.uk)
with Reserved Font Names "Monoton"
```

The font is trademarked as "Monoton is a trademark of vernon adams."

**Sources:** [website/public/fonts/Monoton/OFL.txt:1-2](), [website/public/fonts/Monoton/Monoton-Regular.ttf:10]()

## Usage in Codebase

### Dynamic Font Loading

The Monoton font is loaded at runtime through client-side JavaScript injection. The `FontLoader` component creates a `@font-face` CSS rule with the appropriate asset path based on the environment.

**Environment-Aware Path Resolution:**

```mermaid
graph LR
    subgraph "Asset Path Selection"
        CheckEnv["Check NODE_ENV"]
        IsDev{"Is Development?"}
        DevBasePath["basePath = ''"]
        ProdBasePath["basePath = '/qwen-code-docs'"]
        FontPath["fontPath = basePath + '/fonts/Monoton/Monoton-Regular.ttf'"]
    end
    
    CheckEnv --> IsDev
    IsDev -->|"Yes"| DevBasePath
    IsDev -->|"No"| ProdBasePath
    DevBasePath --> FontPath
    ProdBasePath --> FontPath
    
    style CheckEnv fill:#f9f9f9
    style FontPath fill:#f9f9f9
```

**Title:** Environment-Based Asset Path Resolution for Monoton

**Sources:** [website/app/FontLoader.tsx]() (referenced in context)

### CSS Font Face Declaration

The dynamically injected CSS rule follows this structure:

```css
@font-face {
  font-family: 'Monoton';
  src: url('/qwen-code-docs/fonts/Monoton/Monoton-Regular.ttf') format('truetype');
  font-weight: normal;
  font-style: normal;
}
```

The `format('truetype')` descriptor indicates the font is a TrueType font.

**Sources:** [website/app/FontLoader.tsx]() (referenced in context)

## Technical Details

### Font File Format

The font file uses the TrueType font format (TTF), which contains:
- Glyph outlines as quadratic Bézier curves
- Font metadata tables (name, head, hhea, maxp, etc.)
- Character mapping tables (cmap)
- Kerning and positioning data (GPOS, kern)
- Substitution data (GSUB)

**Binary Structure (Partial):**

| Offset | Table | Description |
|--------|-------|-------------|
| 0x00 | GDEF | Glyph Definition Table |
| 0x73 | GPOS | Glyph Positioning Table |
| 0x24 | GSUB | Glyph Substitution Table |
| ... | OS/2 | OS/2 and Windows Metrics |
| ... | cmap | Character to Glyph Index Mapping |
| ... | glyf | Glyph Data |
| ... | head | Font Header |
| ... | hhea | Horizontal Header |
| ... | hmtx | Horizontal Metrics |
| ... | name | Naming Table |
| ... | post | PostScript Information |

**Sources:** [website/public/fonts/Monoton/Monoton-Regular.ttf:1-5]()

### Glyph Count and Metrics

Based on the font file structure:
- Contains glyphs for extended Latin character set
- Includes OpenType features (kern table for kerning)
- Supports Latin script (latn)
- Contains newt (possibly "newtype") feature

**Sources:** [website/public/fonts/Monoton/Monoton-Regular.ttf:3-4]()

## Comparison with Orbitron

| Property | Monoton | Orbitron |
|----------|---------|----------|
| **Purpose** | Display/decorative | UI text |
| **Weights** | 1 (Regular) | 7 (Variable + 6 static) |
| **Variable Font** | No | Yes |
| **File Format** | TTF | TTF (static), WOFF2 (variable) |
| **Designer** | vernon adams | vernon adams |
| **License** | SIL OFL 1.1 | SIL OFL 1.1 |
| **Primary Use** | Headers, branding | Body text, UI elements |

Both fonts share the same designer and license, but serve different typographic roles in the website's design system.

**Sources:** [website/public/fonts/Monoton/OFL.txt](), [website/public/fonts/Orbitron]() (referenced in context)

## Integration Points

### Application Root Layout

The `FontLoader` component is mounted at the application root level to ensure fonts are available throughout the site:

```mermaid
graph TD
    subgraph "Root Application"
        HTML["HTML Element"]
        Body["Body Element"]
        RootLayout["RootLayout<br/>app/layout.tsx"]
    end
    
    subgraph "Font Loading"
        FontLoader["FontLoader<br/>Client Component"]
        MonotonLoad["Load Monoton font"]
        OrbitronLoad["Load Orbitron fonts"]
    end
    
    subgraph "Application Content"
        LanguageLayout["LanguageLayout<br/>app/[lang]/layout.tsx"]
        Pages["Page Components"]
    end
    
    HTML --> Body
    Body --> RootLayout
    Body --> FontLoader
    FontLoader --> MonotonLoad
    FontLoader --> OrbitronLoad
    RootLayout --> LanguageLayout
    LanguageLayout --> Pages
    
    MonotonLoad -.->|"available to"| Pages
    OrbitronLoad -.->|"available to"| Pages
    
    style FontLoader fill:#f9f9f9
    style MonotonLoad fill:#f9f9f9
```

**Title:** Font Loading in Application Hierarchy

The `FontLoader` is rendered as a sibling to the main application content, ensuring fonts load early in the page lifecycle.

**Sources:** [website/app/layout.tsx]() (referenced in context), [website/app/FontLoader.tsx]() (referenced in context)

## Build and Deployment

### Static Asset Handling

During the Next.js build process:

1. **Development**: Fonts are served from `/fonts/Monoton/Monoton-Regular.ttf`
2. **Production**: Fonts are served from `/qwen-code-docs/fonts/Monoton/Monoton-Regular.ttf`

The `next.config.mjs` configuration sets the `assetPrefix` and `basePath` for GitHub Pages deployment:

```javascript
assetPrefix: '/qwen-code-docs',
basePath: '/qwen-code-docs'
```

**Sources:** [website/next.config.mjs]() (referenced in context)

### Deployment to GitHub Pages

The font file is included in the static output during the `next build` process with `output: "export"`. It is then deployed to GitHub Pages as part of the `/out` directory.

**Deployment Flow:**

1. Next.js builds static site → `out/` directory
2. Font files copied to `out/fonts/Monoton/`
3. GitHub Actions deploys `out/` to `gh-pages` branch
4. Font accessible at `https://qwenlm.github.io/qwen-code-docs/fonts/Monoton/Monoton-Regular.ttf`

**Sources:** [website/next.config.mjs](), [.github/workflows/deploy-docs.yml]() (referenced in context)

## Browser Compatibility

The TrueType font format is widely supported across modern browsers:

| Browser | Support |
|---------|---------|
| Chrome | ✓ All versions |
| Firefox | ✓ All versions |
| Safari | ✓ All versions |
| Edge | ✓ All versions |
| Opera | ✓ All versions |

The `format('truetype')` descriptor in the `@font-face` rule ensures proper font loading behavior.

**Sources:** [website/app/FontLoader.tsx]() (referenced in context)

---

# Page: Documentation Content Structure

# Documentation Content Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/content/de/index.md](website/content/de/index.md)
- [website/content/en/index.md](website/content/en/index.md)
- [website/content/zh/_meta.ts](website/content/zh/_meta.ts)
- [website/content/zh/cli/_meta.ts](website/content/zh/cli/_meta.ts)
- [website/content/zh/core/_meta.ts](website/content/zh/core/_meta.ts)
- [website/content/zh/examples/_meta.ts](website/content/zh/examples/_meta.ts)
- [website/content/zh/index.md](website/content/zh/index.md)
- [website/content/zh/tools/_meta.ts](website/content/zh/tools/_meta.ts)

</details>



## Purpose and Scope

This document describes the organization and structure of the Qwen Code documentation content stored in the `website/content/` directory. It covers the hierarchical arrangement of MDX files, the role of `_meta.ts` navigation metadata files, and the major documentation sections that make up the Qwen Code documentation site. This document focuses on the content files themselves rather than how they are rendered; for information about MDX rendering and component integration, see [MDX Content Rendering](#4.2).

The documentation supports 6 languages (English, Chinese, German, French, Russian, Japanese) with parallel content structures maintained in separate language directories.

---

## Content Directory Structure

The documentation content is organized in a hierarchical directory structure under `website/content/` with language-specific subdirectories:

```
website/content/
├── en/           # English documentation
├── zh/           # Chinese (中文) documentation
├── de/           # German (Deutsch) documentation
├── fr/           # French (Français) documentation
├── ru/           # Russian (Русский) documentation
└── ja/           # Japanese (日本語) documentation
```

Each language directory contains an identical hierarchical structure of documentation sections, with content translated to the respective language.

### Language Directory Layout

```mermaid
graph TB
    LangDir["[lang]/ directory"]
    
    IndexMD["index.md<br/>(Root landing page)"]
    MetaTS["_meta.ts<br/>(Root navigation metadata)"]
    
    TopLevel["Top-level pages:<br/>deployment.md, architecture.md,<br/>troubleshooting.md, etc."]
    
    CLIDir["cli/<br/>(CLI documentation section)"]
    CoreDir["core/<br/>(Core system section)"]
    ToolsDir["tools/<br/>(Tools reference section)"]
    ExamplesDir["examples/<br/>(Code examples section)"]
    
    CLIMeta["cli/_meta.ts"]
    CoreMeta["core/_meta.ts"]
    ToolsMeta["tools/_meta.ts"]
    ExamplesMeta["examples/_meta.ts"]
    
    CLIPages["cli/*.md<br/>(commands.md, configuration.md, etc.)"]
    CorePages["core/*.md<br/>(tools-api.md, memport.md)"]
    ToolsPages["tools/*.md<br/>(file-system.md, shell.md, etc.)"]
    ExamplesPages["examples/*.md<br/>(proxy-script.md)"]
    
    LangDir --> IndexMD
    LangDir --> MetaTS
    LangDir --> TopLevel
    
    LangDir --> CLIDir
    LangDir --> CoreDir
    LangDir --> ToolsDir
    LangDir --> ExamplesDir
    
    CLIDir --> CLIMeta
    CLIDir --> CLIPages
    
    CoreDir --> CoreMeta
    CoreDir --> CorePages
    
    ToolsDir --> ToolsMeta
    ToolsDir --> ToolsPages
    
    ExamplesDir --> ExamplesMeta
    ExamplesDir --> ExamplesPages
```

**Sources:** [website/content/en/index.md:1-41](), [website/content/zh/index.md:1-40](), [website/content/de/index.md:1-40]()

---

## Navigation Metadata System

### The `_meta.ts` File Format

Navigation structure is defined using `_meta.ts` TypeScript files that export an object mapping file/directory names to display titles. These files control:

- The order of navigation items in the sidebar
- Display titles for each section/page
- Hierarchical organization of documentation sections

#### Root Navigation Metadata

The root-level `_meta.ts` file defines the top-level navigation structure:

```typescript
// Example from website/content/zh/_meta.ts
export default {
  index: "欢迎阅读 Qwen Code 文档",
  deployment: "执行与部署",
  architecture: "架构概述",
  cli: "CLI 使用指南",
  core: "核心详情",
  tools: "工具集合",
  checkpointing: "检查点功能",
  extension: "扩展开发",
  "ide-integration": "IDE 集成",
  telemetry: "可观测性",
  examples: "示例代码",
  npm: "包管理",
  // ... additional entries
};
```

**Key characteristics:**
- Keys correspond to file/directory names (without `.md` extension)
- Values are the localized display titles
- Order of keys determines sidebar display order
- Directories (like `cli`, `core`, `tools`) require both a directory and a nested `_meta.ts` file

**Sources:** [website/content/zh/_meta.ts:1-23]()

#### Section-Level Metadata

Each major section directory contains its own `_meta.ts` file defining the navigation for that section:

| Section | Metadata File | Purpose |
|---------|---------------|---------|
| CLI | `cli/_meta.ts` | Navigation for CLI commands, configuration, authentication |
| Core | `core/_meta.ts` | Navigation for core system architecture and APIs |
| Tools | `tools/_meta.ts` | Navigation for individual tool documentation pages |
| Examples | `examples/_meta.ts` | Navigation for example code and scripts |

**Example: Tools Section Metadata**

```typescript
// website/content/zh/tools/_meta.ts
export default {
  index: "工具概述",
  "file-system": "文件系统工具",
  "multi-file": "多文件读取工具",
  shell: "Shell 工具",
  "web-fetch": "Web 获取工具",
  "web-search": "Web 搜索工具",
  memory: "内存工具",
  "todo-write": "Todo 写入工具",
  "mcp-server": "MCP 服务器",
};
```

**Sources:** [website/content/zh/tools/_meta.ts:1-12](), [website/content/zh/cli/_meta.ts:1-11](), [website/content/zh/core/_meta.ts:1-6](), [website/content/zh/examples/_meta.ts:1-4]()

### Metadata Processing Flow

```mermaid
graph LR
    Request["URL Request<br/>/zh/tools/shell"]
    
    GetPageMap["getPageMap()<br/>function"]
    
    LoadRootMeta["Load zh/_meta.ts"]
    LoadToolsMeta["Load zh/tools/_meta.ts"]
    
    BuildNav["Build navigation<br/>structure"]
    
    SidebarData["pageMap object<br/>(navigation data)"]
    
    Sidebar["Nextra Sidebar<br/>component"]
    
    Request --> GetPageMap
    GetPageMap --> LoadRootMeta
    GetPageMap --> LoadToolsMeta
    
    LoadRootMeta --> BuildNav
    LoadToolsMeta --> BuildNav
    
    BuildNav --> SidebarData
    SidebarData --> Sidebar
```

The `getPageMap` function (referenced in system architecture) loads all `_meta.ts` files for a given language and constructs a navigation tree that Nextra uses to render the sidebar.

**Sources:** System diagrams (Diagram 2, Diagram 6)

---

## Major Documentation Sections

### Root Index Page

Each language has an `index.md` file that serves as the documentation landing page. This page provides:

1. **Welcome message** introducing Qwen Code
2. **Overview** of the system architecture (REPL environment, `packages/cli`, `packages/core`)
3. **Navigation guide** listing all major documentation sections with descriptions

The index pages are structured consistently across languages but with localized content.

**English Index Structure:**

| Section | Description |
|---------|-------------|
| Lines 1-3 | Welcome header and introduction |
| Lines 5-7 | Overview explaining Qwen Code architecture |
| Lines 9-40 | Hierarchical list of documentation sections |

**Sources:** [website/content/en/index.md:1-41](), [website/content/zh/index.md:1-40](), [website/content/de/index.md:1-40]()

### CLI Documentation Section

The `cli/` directory contains comprehensive documentation for the command-line interface component (`packages/cli`):

```mermaid
graph TB
    CLIIndex["cli/index.md<br/>'CLI Overview'"]
    
    Commands["cli/commands.md<br/>'Commands Reference'"]
    Config["cli/configuration.md<br/>'Configuration Guide'"]
    Auth["cli/authentication.md<br/>'Authentication Settings'"]
    OpenAI["cli/openai-auth.md<br/>'OpenAI Authentication'"]
    TokenCache["cli/token-caching.md<br/>'Token Caching'"]
    Themes["cli/themes.md<br/>'Theme Configuration'"]
    Tutorials["cli/tutorials.md<br/>'Usage Tutorials'"]
    
    CLIIndex --> Commands
    CLIIndex --> Config
    CLIIndex --> Auth
    CLIIndex --> OpenAI
    CLIIndex --> TokenCache
    CLIIndex --> Themes
    CLIIndex --> Tutorials
```

**Key pages:**
- **commands.md**: Reference for all available CLI commands
- **configuration.md**: Configuration file options and settings
- **authentication.md**: Authentication setup and management
- **themes.md**: Terminal theme customization
- **tutorials.md**: Step-by-step usage guides

**Sources:** [website/content/en/index.md:15-22](), [website/content/zh/cli/_meta.ts:1-11]()

### Core System Documentation

The `core/` directory documents the server-side component (`packages/core`):

```mermaid
graph TB
    CoreIndex["core/index.md<br/>'Core Introduction'"]
    
    ToolsAPI["core/tools-api.md<br/>'Tools API'"]
    Memport["core/memport.md<br/>'Memory Import Processor'"]
    
    CoreIndex --> ToolsAPI
    CoreIndex --> Memport
```

**Content focus:**
- **core/index.md**: Architecture overview of the core server
- **core/tools-api.md**: How tools are managed, exposed, and invoked
- **core/memport.md**: Memory import processing system

**Sources:** [website/content/en/index.md:23-25](), [website/content/zh/core/_meta.ts:1-6]()

### Tools Documentation Section

The `tools/` directory provides detailed reference documentation for each available tool:

#### Tools Inventory

| Tool File | Tool Name | Function |
|-----------|-----------|----------|
| `file-system.md` | File System Tools | `read_file`, `write_file` operations |
| `multi-file.md` | Multi-File Read | `read_many_files` batch operations |
| `shell.md` | Shell Tool | `run_shell_command` execution |
| `web-fetch.md` | Web Fetch Tool | `web_fetch` HTTP requests |
| `web-search.md` | Web Search Tool | `web_search` functionality |
| `memory.md` | Memory Tool | `save_memory` persistence |
| `todo-write.md` | Todo Write Tool | Task management |
| `mcp-server.md` | MCP Server | Model Context Protocol integration |

**Documentation structure for each tool:**
- Tool purpose and use cases
- Function signatures and parameters
- Examples of invocation
- Configuration options
- Error handling and troubleshooting

**Sources:** [website/content/en/index.md:26-33](), [website/content/zh/tools/_meta.ts:1-12]()

### Additional Documentation Sections

#### Top-Level Pages

Several important pages exist at the root level of each language directory:

| Page | Content |
|------|---------|
| `deployment.md` | Execution and deployment instructions |
| `architecture.md` | High-level system architecture overview |
| `troubleshooting.md` | Common issues and FAQ |
| `checkpointing.md` | Checkpointing feature documentation |
| `extension.md` | Extension development guide |
| `ide-integration.md` | IDE integration setup |
| `telemetry.md` | Observability and telemetry |
| `subagents.md` | Subagent system documentation |
| `npm.md` | Package structure details |
| `tos-privacy.md` | Terms of service and privacy |

#### Examples Section

The `examples/` directory contains practical code examples:

```mermaid
graph LR
    ExamplesIndex["examples/index.md<br/>(if exists)"]
    ProxyScript["examples/proxy-script.md<br/>'Proxy Script Example'"]
    
    ExamplesIndex --> ProxyScript
```

**Sources:** [website/content/en/index.md:13-38](), [website/content/zh/examples/_meta.ts:1-4]()

---

## Multi-Language Content Coordination

### Content Synchronization

All 6 language directories maintain parallel structures:

```mermaid
graph TB
    subgraph "Content Files"
        EN_Index["en/index.md"]
        ZH_Index["zh/index.md"]
        DE_Index["de/index.md"]
        FR_Index["fr/index.md"]
        RU_Index["ru/index.md"]
        JA_Index["ja/index.md"]
    end
    
    subgraph "Navigation Metadata"
        EN_Meta["en/_meta.ts"]
        ZH_Meta["zh/_meta.ts"]
        DE_Meta["de/_meta.ts"]
        FR_Meta["fr/_meta.ts"]
        RU_Meta["ru/_meta.ts"]
        JA_Meta["ja/_meta.ts"]
    end
    
    ContentStructure["Common Content<br/>Structure"]
    
    ContentStructure --> EN_Index
    ContentStructure --> ZH_Index
    ContentStructure --> DE_Index
    ContentStructure --> FR_Index
    ContentStructure --> RU_Index
    ContentStructure --> JA_Index
    
    ContentStructure --> EN_Meta
    ContentStructure --> ZH_Meta
    ContentStructure --> DE_Meta
    ContentStructure --> FR_Meta
    ContentStructure --> RU_Meta
    ContentStructure --> JA_Meta
```

**Synchronization requirements:**
- File names must match across all languages
- Directory structures must be identical
- `_meta.ts` files must contain the same keys (with localized values)
- Internal links must use relative paths that work across languages

### Language-Specific Routing

The URL pattern `/{lang}/{path}` routes to the corresponding content file:

| URL | Resolves to |
|-----|-------------|
| `/en/tools/shell` | `content/en/tools/shell.md` |
| `/zh/tools/shell` | `content/zh/tools/shell.md` |
| `/de/cli/configuration` | `content/de/cli/configuration.md` |

This routing is handled by the `[lang]/[[...mdxPath]]` dynamic route pattern (see [Language Routing and Detection](#4.1)).

**Sources:** [website/content/en/index.md:1-41](), [website/content/zh/index.md:1-40](), [website/content/de/index.md:1-40]()

---

## Content File Characteristics

### MDX Format

All documentation files use the `.md` extension but support MDX features:
- Standard Markdown syntax (headers, lists, links, code blocks)
- React components (custom images, callouts, tabs)
- Frontmatter metadata (optional)

### Internal Link Patterns

Documentation uses relative links that preserve language context:

```markdown
<!-- From en/index.md -->
- [Execution and Deployment](./deployment.md)
- [CLI Introduction](./cli/index.md)
- [Tools Overview](./tools/index.md)
```

These relative paths automatically resolve within the current language context when rendered.

### Content Organization Principles

1. **Index-based hierarchy**: Each major section has an `index.md` serving as the section landing page
2. **Flat file structure**: Files within a section directory are not further nested
3. **Consistent naming**: File names use kebab-case (e.g., `ide-integration.md`)
4. **Metadata-driven navigation**: Display order and titles come from `_meta.ts`, not file names

**Sources:** [website/content/en/index.md:13-36]()

---

## Documentation Maintenance Workflow

### Adding a New Documentation Page

To add a new page to the documentation:

1. **Create the MDX file** in the appropriate section directory (e.g., `content/en/cli/new-feature.md`)
2. **Update the `_meta.ts`** file in that section to include the new page:
   ```typescript
   export default {
     // ... existing entries
     "new-feature": "New Feature Guide",
   };
   ```
3. **Replicate across languages**: Create translated versions in all 6 language directories
4. **Update `_meta.ts`** files for all languages with localized titles

### Adding a New Documentation Section

To add a new top-level section:

1. **Create the directory** (e.g., `content/en/new-section/`)
2. **Create `index.md`** as the section landing page
3. **Create `_meta.ts`** to define navigation within the section
4. **Update root `_meta.ts`** to include the new section:
   ```typescript
   export default {
     // ... existing entries
     "new-section": "New Section Title",
   };
   ```
5. **Replicate structure** across all language directories

**Sources:** [website/content/zh/_meta.ts:1-23](), [website/content/zh/tools/_meta.ts:1-12]()

---

## Summary

The Qwen Code documentation content is structured as a hierarchical system of MDX files organized by language and section. The `_meta.ts` metadata files define navigation structure and display titles, enabling Nextra to generate a consistent sidebar across all languages. The content covers four major areas:

1. **CLI documentation** (`cli/`) - Command-line interface usage and configuration
2. **Core documentation** (`core/`) - Server-side architecture and APIs  
3. **Tools documentation** (`tools/`) - Individual tool reference pages
4. **Examples and guides** - Practical usage examples and integration guides

This structure supports 6 languages with parallel content trees, ensuring consistent navigation and organization across all localized versions of the documentation site.

---

# Page: Content Organization and Metadata

# Content Organization and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/content/zh/_meta.ts](website/content/zh/_meta.ts)
- [website/content/zh/cli/_meta.ts](website/content/zh/cli/_meta.ts)
- [website/content/zh/core/_meta.ts](website/content/zh/core/_meta.ts)
- [website/content/zh/examples/_meta.ts](website/content/zh/examples/_meta.ts)
- [website/content/zh/tools/_meta.ts](website/content/zh/tools/_meta.ts)

</details>



## Purpose and Scope

This document details the `_meta.ts` file system used to define navigation structure and content hierarchy across the Qwen Code documentation website. These TypeScript files export structured metadata that controls how documentation sections appear in the sidebar navigation, their display titles, and their ordering. Each documentation language (en, zh, de, fr, ru, ja) maintains its own set of `_meta.ts` files to provide localized navigation labels.

For information about how MDX content files are rendered, see [MDX Content Rendering](#4.2). For details on the multi-language routing system, see [Language Routing and Detection](#4.1).

---

## Metadata File System Architecture

The documentation website uses a hierarchical system of `_meta.ts` files to define navigation structure. Each directory containing documentation pages includes a `_meta.ts` file that specifies the order and display names for pages and subdirectories within that section.

### File Structure Pattern

```mermaid
graph TB
    subgraph "Root Level"
        RootMeta["content/{lang}/_meta.ts<br/>Root navigation structure"]
    end
    
    subgraph "Section Level"
        CLIMeta["content/{lang}/cli/_meta.ts<br/>CLI section navigation"]
        CoreMeta["content/{lang}/core/_meta.ts<br/>Core section navigation"]
        ToolsMeta["content/{lang}/tools/_meta.ts<br/>Tools section navigation"]
        ExamplesMeta["content/{lang}/examples/_meta.ts<br/>Examples section navigation"]
    end
    
    subgraph "Content Files"
        CLIPages["cli/index.md<br/>cli/commands.md<br/>cli/configuration.md<br/>..."]
        CorePages["core/index.md<br/>core/tools-api.md<br/>core/memport.md"]
        ToolsPages["tools/index.md<br/>tools/file-system.md<br/>tools/shell.md<br/>..."]
        ExamplesPages["examples/proxy-script.md"]
    end
    
    subgraph "Navigation System"
        GetPageMap["getPageMap()<br/>Reads _meta.ts files"]
        Sidebar["Nextra Sidebar<br/>Renders navigation"]
    end
    
    RootMeta -->|"References sections"| CLIMeta
    RootMeta -->|"References sections"| CoreMeta
    RootMeta -->|"References sections"| ToolsMeta
    RootMeta -->|"References sections"| ExamplesMeta
    
    CLIMeta -->|"Orders pages"| CLIPages
    CoreMeta -->|"Orders pages"| CorePages
    ToolsMeta -->|"Orders pages"| ToolsPages
    ExamplesMeta -->|"Orders pages"| ExamplesPages
    
    RootMeta --> GetPageMap
    CLIMeta --> GetPageMap
    CoreMeta --> GetPageMap
    ToolsMeta --> GetPageMap
    ExamplesMeta --> GetPageMap
    
    GetPageMap --> Sidebar
```

**Sources:** [website/content/zh/_meta.ts:1-22](), [website/content/zh/cli/_meta.ts:1-10](), [website/content/zh/core/_meta.ts:1-5](), [website/content/zh/tools/_meta.ts:1-11](), [website/content/zh/examples/_meta.ts:1-3]()

---

## Metadata File Structure

Each `_meta.ts` file exports a default object where:
- **Keys** represent file/directory names (without the `.md` extension)
- **Values** are display strings shown in the navigation UI

### Root Level Metadata

The root `_meta.ts` file defines the top-level documentation sections and their order in the sidebar navigation:

```typescript
// Pattern from website/content/zh/_meta.ts
export default {
  index: "Page Title",
  "section-name": "Section Display Title",
  // ... additional sections
};
```

| Key | Display Value (Chinese) | Purpose |
|-----|------------------------|---------|
| `index` | "欢迎阅读 Qwen Code 文档" | Root landing page |
| `deployment` | "执行与部署" | Execution and deployment guide |
| `architecture` | "架构概述" | Architecture overview |
| `cli` | "CLI 使用指南" | CLI usage section |
| `core` | "核心详情" | Core system details |
| `tools` | "工具集合" | Tools collection |
| `checkpointing` | "检查点功能" | Checkpointing features |
| `extension` | "扩展开发" | Extension development |
| `ide-integration` | "IDE 集成" | IDE integration |
| `telemetry` | "可观测性" | Observability/telemetry |
| `examples` | "示例代码" | Example code |
| `npm` | "包管理" | Package management |
| `gemini-ignore` | "忽略文件配置" | Ignore file configuration |
| `integration-tests` | "集成测试" | Integration tests |
| `keyboard-shortcuts` | "快捷键参考" | Keyboard shortcuts |
| `sandbox` | "沙箱机制" | Sandbox mechanism |
| `issue-and-pr-automation` | "自动化处理" | Issue/PR automation |
| `troubleshooting` | "故障排除" | Troubleshooting |
| `tos-privacy` | "服务条款与隐私" | Terms of service & privacy |
| `Uninstall` | "卸载指南" | Uninstall guide |

**Sources:** [website/content/zh/_meta.ts:1-22]()

---

## Section-Level Metadata

Each major documentation section maintains its own `_meta.ts` file to organize subsection pages.

### CLI Section Organization

The CLI section metadata defines pages related to command-line interface usage:

```mermaid
graph LR
    CLIMeta["cli/_meta.ts"]
    
    CLIMeta -->|"index"| Overview["CLI 概述"]
    CLIMeta -->|"commands"| Commands["命令参考"]
    CLIMeta -->|"configuration"| Config["配置指南"]
    CLIMeta -->|"authentication"| Auth["认证设置"]
    CLIMeta -->|"openai-auth"| OpenAI["OpenAI 认证"]
    CLIMeta -->|"token-caching"| Tokens["Token 缓存"]
    CLIMeta -->|"themes"| Themes["主题配置"]
    CLIMeta -->|"tutorials"| Tutorials["使用教程"]
```

| Key | Display Value | Corresponding File |
|-----|---------------|-------------------|
| `index` | "CLI 概述" | `cli/index.md` |
| `commands` | "命令参考" | `cli/commands.md` |
| `configuration` | "配置指南" | `cli/configuration.md` |
| `authentication` | "认证设置" | `cli/authentication.md` |
| `openai-auth` | "OpenAI 认证" | `cli/openai-auth.md` |
| `token-caching` | "Token 缓存" | `cli/token-caching.md` |
| `themes` | "主题配置" | `cli/themes.md` |
| `tutorials` | "使用教程" | `cli/tutorials.md` |

**Sources:** [website/content/zh/cli/_meta.ts:1-10]()

### Core Section Organization

The Core section metadata organizes documentation about the internal system architecture:

| Key | Display Value | Corresponding File |
|-----|---------------|-------------------|
| `index` | "核心概述" | `core/index.md` |
| `tools-api` | "工具 API" | `core/tools-api.md` |
| `memport` | "内存导入处理器" | `core/memport.md` |

**Sources:** [website/content/zh/core/_meta.ts:1-5]()

### Tools Section Organization

The Tools section metadata catalogs individual tool documentation pages:

```mermaid
graph TB
    ToolsMeta["tools/_meta.ts"]
    
    ToolsMeta -->|"index"| ToolsIndex["工具概述"]
    ToolsMeta -->|"file-system"| FileSystem["文件系统工具"]
    ToolsMeta -->|"multi-file"| MultiFile["多文件读取工具"]
    ToolsMeta -->|"shell"| Shell["Shell 工具"]
    ToolsMeta -->|"web-fetch"| WebFetch["Web 获取工具"]
    ToolsMeta -->|"web-search"| WebSearch["Web 搜索工具"]
    ToolsMeta -->|"memory"| Memory["内存工具"]
    ToolsMeta -->|"todo-write"| TodoWrite["Todo 写入工具"]
    ToolsMeta -->|"mcp-server"| MCP["MCP 服务器"]
```

| Key | Display Value | Corresponding File |
|-----|---------------|-------------------|
| `index` | "工具概述" | `tools/index.md` |
| `file-system` | "文件系统工具" | `tools/file-system.md` |
| `multi-file` | "多文件读取工具" | `tools/multi-file.md` |
| `shell` | "Shell 工具" | `tools/shell.md` |
| `web-fetch` | "Web 获取工具" | `tools/web-fetch.md` |
| `web-search` | "Web 搜索工具" | `tools/web-search.md` |
| `memory` | "内存工具" | `tools/memory.md` |
| `todo-write` | "Todo 写入工具" | `tools/todo-write.md` |
| `mcp-server` | "MCP 服务器" | `tools/mcp-server.md` |

**Sources:** [website/content/zh/tools/_meta.ts:1-11]()

### Examples Section Organization

The Examples section has minimal structure with a single example:

| Key | Display Value | Corresponding File |
|-----|---------------|-------------------|
| `proxy-script` | "代理脚本示例" | `examples/proxy-script.md` |

**Sources:** [website/content/zh/examples/_meta.ts:1-3]()

---

## Integration with Navigation System

The `_meta.ts` files are consumed by the Nextra documentation theme to generate the sidebar navigation structure. The system reads these files during the build process and at runtime to construct the navigation tree.

### Metadata Processing Flow

```mermaid
graph TD
    subgraph "Build Time"
        MetaFiles["_meta.ts files<br/>6 languages × N sections"]
        TypeScript["TypeScript Compiler<br/>Compile to .js"]
        StaticGen["Next.js Static Generation<br/>generateStaticParams()"]
    end
    
    subgraph "Runtime Navigation"
        GetPageMap["getPageMap(lang)<br/>Load language-specific metadata"]
        PageMapData["pageMap object<br/>{name, route, children, ...}"]
        NextraLayout["Nextra Layout<br/>nextra-theme-docs"]
        Sidebar["Sidebar Component<br/>Rendered navigation tree"]
    end
    
    subgraph "URL Resolution"
        URLRequest["URL: /{lang}/cli/configuration"]
        RouteMatch["Match _meta.ts key<br/>'configuration'"]
        DisplayTitle["Display: '配置指南'"]
    end
    
    MetaFiles --> TypeScript
    TypeScript --> StaticGen
    StaticGen --> GetPageMap
    
    GetPageMap --> PageMapData
    PageMapData --> NextraLayout
    NextraLayout --> Sidebar
    
    URLRequest --> RouteMatch
    MetaFiles --> RouteMatch
    RouteMatch --> DisplayTitle
    Sidebar --> DisplayTitle
```

**Sources:** [website/content/zh/_meta.ts:1-22](), [website/content/zh/cli/_meta.ts:1-10](), [website/content/zh/core/_meta.ts:1-5](), [website/content/zh/tools/_meta.ts:1-11](), [website/content/zh/examples/_meta.ts:1-3]()

### Key Components

The metadata system integrates with several key components:

1. **`getPageMap()` function** - Loads the metadata structure for a specific language
2. **`LanguageLayout` component** - Passes the pageMap to Nextra's layout system
3. **Nextra theme** - Renders the sidebar navigation based on pageMap structure
4. **URL routing** - Maps URL segments to metadata keys to resolve page titles

---

## Multi-Language Metadata Replication

The metadata structure is replicated across all supported languages, with each language providing translated display values for the same structural keys.

### Language-Specific Metadata Structure

```mermaid
graph TB
    subgraph "Language Directories"
        EN["content/en/"]
        ZH["content/zh/"]
        DE["content/de/"]
        FR["content/fr/"]
        RU["content/ru/"]
        JA["content/ja/"]
    end
    
    subgraph "Identical Keys, Translated Values"
        Structure["Same structure:<br/>_meta.ts<br/>cli/_meta.ts<br/>core/_meta.ts<br/>tools/_meta.ts<br/>examples/_meta.ts"]
    end
    
    subgraph "Example: 'tools' key"
        ENTools["en: 'Tools Collection'"]
        ZHTools["zh: '工具集合'"]
        DETools["de: 'Werkzeugsammlung'"]
        FRTools["fr: 'Collection d'outils'"]
        RUTools["ru: 'Коллекция инструментов'"]
        JATools["ja: 'ツールコレクション'"]
    end
    
    EN --> Structure
    ZH --> Structure
    DE --> Structure
    FR --> Structure
    RU --> Structure
    JA --> Structure
    
    Structure --> ENTools
    Structure --> ZHTools
    Structure --> DETools
    Structure --> FRTools
    Structure --> RUTools
    Structure --> JATools
```

**Sources:** [website/content/zh/_meta.ts:1-22](), [website/content/zh/cli/_meta.ts:1-10](), [website/content/zh/core/_meta.ts:1-5](), [website/content/zh/tools/_meta.ts:1-11](), [website/content/zh/examples/_meta.ts:1-3]()

### Consistency Requirements

For the navigation system to function correctly across all languages:

- **Structural keys must match** - The object keys in `_meta.ts` files must be identical across all languages
- **File paths must align** - The corresponding `.md` files must exist at the same relative paths
- **Section structure must mirror** - Subdirectory hierarchies must be consistent
- **Only values are translated** - Display strings are localized, but keys remain in English

---

## Metadata Best Practices

### Key Naming Conventions

The metadata keys follow specific naming patterns:

- **File references** - Match the MDX filename without extension (e.g., `"configuration"` → `configuration.md`)
- **Directory references** - Match the subdirectory name (e.g., `"cli"` → `cli/` directory)
- **URL-safe format** - Keys use kebab-case with hyphens (e.g., `"ide-integration"`, `"multi-file"`)
- **Special case** - The `index` key always refers to the section's index page

### Display Value Guidelines

Display values in metadata should:

- **Be concise** - Keep titles short for sidebar readability
- **Be descriptive** - Clearly indicate page content
- **Use native language** - Provide fully translated strings appropriate to the language
- **Maintain consistency** - Use consistent terminology across related sections

---

## Navigation Ordering

The order of keys in the `_meta.ts` object determines the order of items in the navigation sidebar. Items appear in the same sequence they are defined in the exported object.

### Ordering Strategy

Common patterns for ordering documentation sections:

1. **Index first** - The section overview always appears first (`index` key)
2. **Getting started** - Introductory content appears early (e.g., `commands`, `configuration`)
3. **Core features** - Main functionality in the middle
4. **Advanced topics** - Specialized content later (e.g., `themes`, `tutorials`)
5. **Reference material** - Technical details toward the end

**Sources:** [website/content/zh/_meta.ts:1-22](), [website/content/zh/cli/_meta.ts:1-10](), [website/content/zh/core/_meta.ts:1-5](), [website/content/zh/tools/_meta.ts:1-11](), [website/content/zh/examples/_meta.ts:1-3]()

---

# Page: Qwen Code System Documentation

# Qwen Code System Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/content/de/index.md](website/content/de/index.md)
- [website/content/en/index.md](website/content/en/index.md)
- [website/content/zh/index.md](website/content/zh/index.md)

</details>



## Purpose and Scope

This page documents the **Qwen Code system** as described in the documentation content itself - what Qwen Code is, its architecture, and how its components interact. This covers the technical system that the documentation website describes, not the website implementation.

For information about how the documentation content is organized using `_meta.ts` files, see [Content Organization and Metadata](#8.1). For details on the specific documentation pages covering CLI configuration and deployment, see [CLI Configuration and Deployment Documentation](#8.3).

## System Overview

Qwen Code is a command-line interface (CLI) tool that enables interaction with AI code models through a terminal-based Read-Eval-Print Loop (REPL) environment. The system is architected as a client-server application with two primary packages:

| Package | Role | Description |
|---------|------|-------------|
| `packages/cli` | Client Application | Command-line interface that users interact with directly |
| `packages/core` | Local Server | Backend server that manages AI model communication and tool execution |

The system provides an extensible toolkit for common development tasks including file system operations, shell command execution, web fetching, and memory management.

**Sources:** [website/content/en/index.md:1-7](), [website/content/zh/index.md:1-7](), [website/content/de/index.md:1-7]()

## Architecture Components

### Client-Server Architecture

```mermaid
graph TB
    User["User Terminal"]
    
    subgraph "packages/cli"
        CLI["CLI Application"]
        REPL["REPL Interface"]
        Commands["Command Parser"]
    end
    
    subgraph "packages/core"
        Server["Core Server"]
        ToolManager["Tool Management System"]
        AIInterface["AI Model Interface"]
    end
    
    subgraph "Tool Ecosystem"
        FileSystem["File System Tools<br/>read_file, write_file"]
        MultiFile["Multi-File Tool<br/>read_many_files"]
        Shell["Shell Tool<br/>run_shell_command"]
        WebFetch["Web Fetch Tool<br/>web_fetch"]
        WebSearch["Web Search Tool<br/>web_search"]
        Memory["Memory Tool<br/>save_memory"]
    end
    
    User --> REPL
    REPL --> Commands
    Commands --> CLI
    CLI --> Server
    Server --> AIInterface
    Server --> ToolManager
    ToolManager --> FileSystem
    ToolManager --> MultiFile
    ToolManager --> Shell
    ToolManager --> WebFetch
    ToolManager --> WebSearch
    ToolManager --> Memory
```

**Sources:** [website/content/en/index.md:5-7](), [website/content/zh/index.md:5-7]()

### packages/cli - Client Application

The `packages/cli` package provides the user-facing command-line interface. It implements the REPL environment where users can interact with AI models through natural language commands. The CLI handles:

- Command input and parsing
- User session management
- Configuration management
- Extension loading
- IDE integration capabilities
- Telemetry collection

The CLI communicates with the local server component to execute AI model requests and tool invocations.

**Sources:** [website/content/en/index.md:7](), [website/content/en/index.md:15-22]()

### packages/core - Local Server

The `packages/core` package implements the backend server that:

- Manages AI model communication
- Exposes and manages the tool ecosystem via a Tools API
- Handles tool execution and result processing
- Provides security boundaries for tool operations

The core server acts as an intermediary between the CLI client and both AI models and system-level operations, ensuring controlled and safe execution of tools.

**Sources:** [website/content/en/index.md:7](), [website/content/en/index.md:23-25]()

## Tool Ecosystem Architecture

```mermaid
graph LR
    subgraph "Core Tool Management"
        ToolsAPI["Tools API<br/>packages/core"]
    end
    
    subgraph "File Operations"
        ReadFile["read_file"]
        WriteFile["write_file"]
        ReadMany["read_many_files"]
    end
    
    subgraph "System Operations"
        ShellCmd["run_shell_command"]
    end
    
    subgraph "Web Operations"
        WebFetch["web_fetch"]
        WebSearch["web_search"]
    end
    
    subgraph "State Management"
        SaveMem["save_memory"]
    end
    
    ToolsAPI --> ReadFile
    ToolsAPI --> WriteFile
    ToolsAPI --> ReadMany
    ToolsAPI --> ShellCmd
    ToolsAPI --> WebFetch
    ToolsAPI --> WebSearch
    ToolsAPI --> SaveMem
```

The `packages/core` component manages a comprehensive tool ecosystem that extends the capabilities of the AI models:

| Tool | Function Name | Purpose |
|------|---------------|---------|
| File System Tools | `read_file`, `write_file` | Read from and write to the file system |
| Multi-File Read Tool | `read_many_files` | Efficiently read multiple files in a single operation |
| Shell Tool | `run_shell_command` | Execute shell commands |
| Web Fetch Tool | `web_fetch` | Retrieve content from web URLs |
| Web Search Tool | `web_search` | Perform web searches |
| Memory Tool | `save_memory` | Persist information across sessions |

**Sources:** [website/content/en/index.md:7](), [website/content/en/index.md:26-33]()

## Component Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "packages/cli<br/>REPL Interface"
    participant Core as "packages/core<br/>Server"
    participant ToolsAPI as "Tools API"
    participant Tool as "Specific Tool<br/>(e.g., read_file)"
    participant AI as "AI Model"
    
    User->>CLI: "Enter command"
    CLI->>Core: "Send request"
    Core->>AI: "Process with AI"
    AI->>Core: "Request tool invocation"
    Core->>ToolsAPI: "Route tool request"
    ToolsAPI->>Tool: "Execute tool"
    Tool->>ToolsAPI: "Return result"
    ToolsAPI->>Core: "Tool result"
    Core->>AI: "Provide tool result"
    AI->>Core: "Generate response"
    Core->>CLI: "Return response"
    CLI->>User: "Display result"
```

This diagram illustrates the typical interaction flow when a user issues a command that requires tool execution:

1. User enters a command in the REPL provided by `packages/cli`
2. CLI sends the request to the `packages/core` server
3. Core processes the request through the AI model interface
4. AI model determines it needs a tool (e.g., `read_file`)
5. Core routes the tool request through the Tools API
6. The specific tool executes and returns results
7. Results flow back through Core to the AI model
8. AI model generates a response incorporating the tool results
9. Response is displayed to the user via the CLI

**Sources:** [website/content/en/index.md:5-7]()

## Extended Features and Capabilities

Beyond the core CLI and tool ecosystem, Qwen Code provides several extended capabilities documented across the content structure:

### Checkpointing

Session state management allowing users to save and restore conversation contexts.

**Sources:** [website/content/en/index.md:19]()

### Extensions

Extensibility framework for adding custom functionality to the CLI.

**Sources:** [website/content/en/index.md:20]()

### IDE Integration

Integration points allowing the CLI to connect with code editors for enhanced workflows.

**Sources:** [website/content/en/index.md:21]()

### Telemetry

Observability features for monitoring CLI usage and performance.

**Sources:** [website/content/en/index.md:22]()

### Subagents

Specialized AI assistants designed for focused tasks with comprehensive management capabilities.

**Sources:** [website/content/en/index.md:34]()

## Documentation Content Hierarchy

The documentation content is organized hierarchically to cover all aspects of the Qwen Code system:

```mermaid
graph TB
    Root["Index Page<br/>System Overview"]
    
    Deployment["Execution & Deployment"]
    Architecture["Architecture Overview"]
    Troubleshooting["Troubleshooting Guide"]
    
    CLI_Section["CLI Usage Section"]
    CLI_Intro["CLI Introduction"]
    CLI_Commands["Commands Reference"]
    CLI_Config["Configuration"]
    CLI_Other["Checkpointing, Extensions,<br/>IDE Integration, Telemetry"]
    
    Core_Section["Core Details Section"]
    Core_Intro["Core Introduction"]
    Core_ToolsAPI["Tools API Documentation"]
    
    Tools_Section["Tools Section"]
    Tools_Overview["Tools Overview"]
    Tools_Specific["Individual Tool Docs<br/>File System, Multi-File, Shell,<br/>Web Fetch, Web Search, Memory"]
    
    Other["Subagents, Contributing,<br/>NPM, ToS/Privacy"]
    
    Root --> Deployment
    Root --> Architecture
    Root --> Troubleshooting
    Root --> CLI_Section
    Root --> Core_Section
    Root --> Tools_Section
    Root --> Other
    
    CLI_Section --> CLI_Intro
    CLI_Section --> CLI_Commands
    CLI_Section --> CLI_Config
    CLI_Section --> CLI_Other
    
    Core_Section --> Core_Intro
    Core_Section --> Core_ToolsAPI
    
    Tools_Section --> Tools_Overview
    Tools_Section --> Tools_Specific
```

Each section provides comprehensive coverage of its respective component:

- **Deployment:** Instructions for running Qwen Code
- **Architecture:** High-level design and component interaction
- **CLI Usage:** Complete documentation for `packages/cli` functionality
- **Core Details:** Technical documentation for `packages/core` internals
- **Tools:** Individual documentation pages for each tool in the ecosystem
- **Supporting Sections:** Subagents, contributing guidelines, package structure, troubleshooting

**Sources:** [website/content/en/index.md:10-39](), [website/content/zh/index.md:10-38](), [website/content/de/index.md:10-40]()

## Multi-Language Documentation Support

The Qwen Code system documentation is provided in six languages:

| Language | Code | Index Path |
|----------|------|------------|
| English | `en` | `website/content/en/index.md` |
| Chinese | `zh` | `website/content/zh/index.md` |
| German | `de` | `website/content/de/index.md` |
| French | `fr` | `website/content/fr/index.md` |
| Russian | `ru` | `website/content/ru/index.md` |
| Japanese | `ja` | `website/content/ja/index.md` |

Each language maintains the complete documentation structure, with translations covering all sections from system overview through detailed tool documentation. The content structure and hierarchy remain consistent across all languages.

**Sources:** [website/content/en/index.md:1](), [website/content/zh/index.md:1](), [website/content/de/index.md:1]()

---

# Page: CLI Configuration and Deployment Documentation

# CLI Configuration and Deployment Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/content/de/cli/commands.md](website/content/de/cli/commands.md)
- [website/content/de/cli/configuration.md](website/content/de/cli/configuration.md)
- [website/content/de/cli/themes.md](website/content/de/cli/themes.md)
- [website/content/de/deployment.md](website/content/de/deployment.md)
- [website/content/de/examples/proxy-script.md](website/content/de/examples/proxy-script.md)
- [website/content/de/extension.md](website/content/de/extension.md)
- [website/content/de/gemini-ignore.md](website/content/de/gemini-ignore.md)
- [website/content/de/keyboard-shortcuts.md](website/content/de/keyboard-shortcuts.md)
- [website/content/de/qwen-ignore.md](website/content/de/qwen-ignore.md)
- [website/content/en/troubleshooting.md](website/content/en/troubleshooting.md)
- [website/content/fr/cli/configuration.md](website/content/fr/cli/configuration.md)

</details>



## Purpose and Scope

This document describes the documentation content covering Qwen Code CLI configuration, deployment options, troubleshooting guidance, and example usage patterns. The documentation provides comprehensive coverage of how users can configure and deploy the Qwen Code CLI tool across different environments and platforms.

For information about the overall Qwen Code system architecture, see [Qwen Code System Documentation](#8.2). For content organization and navigation metadata, see [Content Organization and Metadata](#8.1).

## Configuration Documentation Structure

The configuration documentation is organized into multiple layers, providing comprehensive guidance for users at different levels of expertise.

### Configuration Hierarchy and File System

```mermaid
graph TD
    subgraph "Configuration Priority (Lowest to Highest)"
        DefaultValues["1. Hard-coded Defaults<br/>In application code"]
        SystemDefaults["2. System Defaults<br/>/etc/qwen-code/system-defaults.json<br/>QWEN_CODE_SYSTEM_DEFAULTS_PATH"]
        UserSettings["3. User Settings<br/>~/.qwen/settings.json"]
        ProjectSettings["4. Project Settings<br/>.qwen/settings.json"]
        SystemSettings["5. System Settings<br/>/etc/qwen-code/settings.json<br/>QWEN_CODE_SYSTEM_SETTINGS_PATH"]
        EnvVars["6. Environment Variables<br/>.env files, shell exports"]
        CLIArgs["7. Command-Line Arguments<br/>--flag values"]
    end
    
    subgraph "Project .qwen Directory"
        QwenDir[".qwen/"]
        QwenSettings[".qwen/settings.json"]
        QwenContext[".qwen/QWEN.md"]
        QwenSandbox[".qwen/sandbox.Dockerfile"]
        QwenAgents[".qwen/agents/"]
        QwenCommands[".qwen/commands/"]
    end
    
    DefaultValues --> SystemDefaults
    SystemDefaults --> UserSettings
    UserSettings --> ProjectSettings
    ProjectSettings --> SystemSettings
    SystemSettings --> EnvVars
    EnvVars --> CLIArgs
    
    QwenDir --> QwenSettings
    QwenDir --> QwenContext
    QwenDir --> QwenSandbox
    QwenDir --> QwenAgents
    QwenDir --> QwenCommands
    
    style CLIArgs fill:#d4d4d4
    style QwenDir fill:#d4d4d4
```

The documentation explains a seven-layer configuration hierarchy where each layer can override values from lower layers. The `.qwen/` directory serves as the central location for project-specific configuration and customization.

**Sources:** [website/content/de/cli/configuration.md:1-16](), [website/content/fr/cli/configuration.md:1-16]()

### Settings File Documentation

```mermaid
graph LR
    subgraph "settings.json File Locations"
        L1["System Defaults<br/>Lowest priority"]
        L2["User Settings<br/>~/.qwen/"]
        L3["Project Settings<br/>.qwen/"]
        L4["System Settings<br/>Highest priority"]
    end
    
    subgraph "Key Configuration Categories"
        ToolConfig["Tool Configuration<br/>coreTools, allowedTools<br/>excludeTools, allowMCPServers"]
        Behavior["Behavior Settings<br/>autoAccept, vimMode<br/>sandbox, theme"]
        Discovery["Tool Discovery<br/>toolDiscoveryCommand<br/>toolCallCommand<br/>mcpServers"]
        FileHandling["File Handling<br/>fileFiltering, contextFileName<br/>respectGitIgnore"]
        Telemetry["Observability<br/>telemetry, usageStatisticsEnabled"]
        Checkpointing["State Management<br/>checkpointing"]
    end
    
    L1 --> L2
    L2 --> L3
    L3 --> L4
    
    L4 --> ToolConfig
    L4 --> Behavior
    L4 --> Discovery
    L4 --> FileHandling
    L4 --> Telemetry
    L4 --> Checkpointing
```

The documentation organizes configuration options into logical categories. Each `settings.json` file can contain any combination of these settings, with environment variable substitution supported via `$VAR_NAME` or `${VAR_NAME}` syntax.

**Sources:** [website/content/de/cli/configuration.md:17-44](), [website/content/fr/cli/configuration.md:17-44]()

### Core Configuration Options

The documentation provides detailed specifications for each configuration option:

| Configuration Option | Type | Default | Purpose |
|---------------------|------|---------|---------|
| `contextFileName` | string or array | `"QWEN.md"` | Specifies context file name(s) for hierarchical memory |
| `bugCommand.urlTemplate` | string | GitHub issues URL | Custom URL template for `/bug` command |
| `fileFiltering.respectGitIgnore` | boolean | `true` | Honor `.gitignore` patterns in file operations |
| `fileFiltering.enableRecursiveFileSearch` | boolean | `true` | Enable recursive file search for `@` completions |
| `fileFiltering.disableFuzzySearch` | boolean | `false` | Disable fuzzy matching for performance |
| `coreTools` | array | All tools | Whitelist of core tools to enable |
| `allowedTools` | array | `undefined` | Tools that skip confirmation dialog |
| `excludeTools` | array | `[]` | Tools to exclude from model |
| `allowMCPServers` | array | All servers | Whitelist of MCP server names |
| `excludeMCPServers` | array | `[]` | MCP servers to exclude |
| `autoAccept` | boolean | `false` | Auto-approve safe tool calls |
| `theme` | string | `"Default"` | Visual theme name or file path |
| `vimMode` | boolean | `false` | Enable vim-style input editing |
| `sandbox` | boolean or string | `false` | Sandboxing mode configuration |

**Sources:** [website/content/de/cli/configuration.md:45-269](), [website/content/fr/cli/configuration.md:45-255]()

### MCP Server Configuration

```mermaid
graph TD
    subgraph "mcpServers Configuration"
        MCPConfig["mcpServers object<br/>in settings.json"]
        
        ServerDef["Server Definition<br/><SERVER_NAME>"]
        
        StdioMode["Standard I/O Mode<br/>command + args + env + cwd"]
        SSEMode["SSE Mode<br/>url + headers"]
        HTTPMode["HTTP Mode<br/>httpUrl + headers"]
        
        ToolFilter["Tool Filtering<br/>includeTools (whitelist)<br/>excludeTools (blacklist)"]
        
        ServerProps["Server Properties<br/>timeout, trust<br/>description"]
    end
    
    MCPConfig --> ServerDef
    ServerDef --> StdioMode
    ServerDef --> SSEMode
    ServerDef --> HTTPMode
    ServerDef --> ToolFilter
    ServerDef --> ServerProps
    
    style MCPConfig fill:#d4d4d4
```

The documentation specifies three transport modes for MCP servers: standard I/O (process-based), SSE (Server-Sent Events), and HTTP streaming. Priority order is `httpUrl` > `url` > `command` when multiple are specified.

**Sources:** [website/content/de/cli/configuration.md:151-208](), [website/content/fr/cli/configuration.md:151-206]()

### Environment Variables Documentation

```mermaid
graph LR
    subgraph "Environment Variable Loading"
        CWD[".env in current directory"]
        Parent[".env in parent directories<br/>until .git or home"]
        Home["~/.env"]
        ShellEnv["Shell environment<br/>export statements"]
    end
    
    subgraph "Key Environment Variables"
        Auth["Authentication<br/>OPENAI_API_KEY<br/>OPENAI_BASE_URL<br/>OPENAI_MODEL"]
        Sandbox["Sandboxing<br/>GEMINI_SANDBOX<br/>SEATBELT_PROFILE"]
        Debug["Debugging<br/>DEBUG<br/>DEBUG_MODE<br/>NO_COLOR"]
        Features["Features<br/>TAVILY_API_KEY<br/>CODE_ASSIST_ENDPOINT<br/>CLI_TITLE"]
    end
    
    subgraph "Exclusion Behavior"
        ProjectEnv[".env file<br/>(DEBUG excluded)"]
        QwenEnv[".qwen/.env<br/>(never excluded)"]
        ExcludedVars["excludedProjectEnvVars<br/>in settings.json"]
    end
    
    CWD --> Parent
    Parent --> Home
    Home --> ShellEnv
    
    ShellEnv --> Auth
    ShellEnv --> Sandbox
    ShellEnv --> Debug
    ShellEnv --> Features
    
    ProjectEnv --> ExcludedVars
    QwenEnv -.->|overrides| ExcludedVars
```

The documentation explains automatic `.env` file loading with a search path from current directory to project root to home directory. Certain variables like `DEBUG` are excluded from project `.env` files to prevent interference with CLI behavior.

**Sources:** [website/content/de/cli/configuration.md:311-364](), [website/content/fr/cli/configuration.md:305-349]()

### Command-Line Arguments

The documentation catalogs 30+ command-line flags organized by function:

| Category | Flags | Purpose |
|----------|-------|---------|
| Model Selection | `--model`, `-m` | Specify model for session |
| Prompting | `--prompt`, `-p`<br/>`--prompt-interactive`, `-i` | Non-interactive or interactive prompt |
| Sandboxing | `--sandbox`, `-s`<br/>`--sandbox-image` | Enable sandbox mode |
| Approval | `--yolo`<br/>`--approval-mode` | Auto-approval behavior |
| Tools | `--allowed-tools` | Tools bypassing confirmation |
| Telemetry | `--telemetry`<br/>`--telemetry-target`<br/>`--telemetry-otlp-endpoint` | Observability configuration |
| Extensions | `--extensions`, `-e`<br/>`--list-extensions`, `-l` | Extension management |
| Multi-directory | `--include-directories` | Add workspace directories |
| Debugging | `--debug`, `-d`<br/>`--openai-logging` | Debug output control |

**Sources:** [website/content/de/cli/configuration.md:365-439](), [website/content/fr/cli/configuration.md:351-439]()

### Context Files (Hierarchical Memory)

```mermaid
graph TB
    subgraph "Context File Discovery"
        Global["Global Context<br/>~/.qwen/QWEN.md"]
        ProjectRoot["Project Root & Parents<br/>search upward to .git or home"]
        Subdirs["Subdirectories<br/>search downward<br/>(max 200 dirs)"]
    end
    
    subgraph "Memory System"
        Concat["Concatenation<br/>with origin markers"]
        Import["Import Processing<br/>@path/to/file.md syntax"]
        SystemPrompt["System Prompt Context"]
    end
    
    subgraph "UI Indicators"
        Footer["Footer Display<br/>file count"]
        MemoryCmd["/memory show<br/>/memory refresh"]
    end
    
    Global --> Concat
    ProjectRoot --> Concat
    Subdirs --> Concat
    
    Concat --> Import
    Import --> SystemPrompt
    
    SystemPrompt --> Footer
    SystemPrompt --> MemoryCmd
    
    style SystemPrompt fill:#d4d4d4
```

The documentation describes a sophisticated hierarchical context system where `QWEN.md` files (or custom-named files via `contextFileName`) are discovered from multiple locations and concatenated to form the AI's instructional context. The system supports modular imports and provides UI feedback.

**Sources:** [website/content/de/cli/configuration.md:440-500]()

### Sandboxing Configuration

```mermaid
graph TD
    subgraph "Sandbox Activation Methods"
        Flag["--sandbox or -s flag"]
        EnvVar["GEMINI_SANDBOX env var"]
        YoloMode["--yolo or --approval-mode=yolo<br/>(sandbox enabled by default)"]
    end
    
    subgraph "Sandbox Types"
        Docker["Docker<br/>qwen-code-sandbox image"]
        Podman["Podman<br/>container runtime"]
        Seatbelt["macOS Seatbelt<br/>sandbox-exec profiles"]
        CustomDockerfile[".qwen/sandbox.Dockerfile<br/>custom image"]
    end
    
    subgraph "Custom Profiles"
        MacOSProfiles["macOS Profiles<br/>.qwen/sandbox-macos-<name>.sb"]
        PermissiveOpen["permissive-open<br/>(default)"]
        Strict["strict<br/>(deny-by-default)"]
        Custom["custom<br/>(user-defined)"]
    end
    
    Flag --> Docker
    EnvVar --> Docker
    YoloMode --> Docker
    
    Docker --> CustomDockerfile
    Docker -.-> Podman
    
    Seatbelt --> PermissiveOpen
    Seatbelt --> Strict
    Seatbelt --> Custom
    
    Custom --> MacOSProfiles
    
    style Docker fill:#d4d4d4
```

The documentation explains sandboxing as an isolation mechanism for potentially unsafe operations. The default is a pre-built Docker image, but users can customize via `.qwen/sandbox.Dockerfile` or macOS Seatbelt profiles.

**Sources:** [website/content/de/cli/configuration.md:502-534]()

## Deployment Documentation

### Execution Methods

```mermaid
graph TD
    subgraph "Deployment Options"
        Standard["1. Standard Installation<br/>npm install -g @qwen-code/qwen-code"]
        NPX["2. NPX Execution<br/>npx @qwen-code/qwen-code"]
        SandboxDocker["3. Sandbox Container<br/>docker run ghcr.io/qwenlm/qwen-code"]
        Source["4. From Source<br/>npm run start"]
        GitHubDirect["5. Latest Commit<br/>npx https://github.com/QwenLM/qwen-code"]
    end
    
    subgraph "Build Processes"
        NPMBuild["NPM Build<br/>tsc compilation<br/>dist/ output"]
        ESBuild["GitHub npx Build<br/>esbuild bundling<br/>single file"]
        DockerBuild["Container Build<br/>sandbox image with<br/>pre-installed qwen"]
    end
    
    Standard --> NPMBuild
    NPX --> NPMBuild
    Source --> NPMBuild
    
    SandboxDocker --> DockerBuild
    
    GitHubDirect --> ESBuild
    
    style Standard fill:#d4d4d4
    style SandboxDocker fill:#d4d4d4
```

The documentation presents five execution methods catering to different use cases: end users, CI/CD environments, security-conscious deployments, contributors, and testers of bleeding-edge features.

**Sources:** [website/content/de/deployment.md:5-86]()

### NPM Package Architecture

```mermaid
graph LR
    subgraph "NPM Registry Packages"
        CorePkg["@qwen-code/qwen-code-core<br/>Backend logic & tool execution"]
        CLIPkg["@qwen-code/qwen-code<br/>User-facing frontend"]
    end
    
    subgraph "Build Pipeline"
        TSC["TypeScript Compiler (tsc)<br/>TS -> JS transpilation"]
        Dist["dist/ directory<br/>Published to NPM"]
    end
    
    subgraph "Container Registry"
        SandboxImg["qwen-code-sandbox<br/>Docker image<br/>Pre-installed CLI"]
    end
    
    CorePkg --> TSC
    CLIPkg --> TSC
    TSC --> Dist
    Dist --> NPM["NPM Registry"]
    
    SandboxImg --> Registry["Container Registry"]
    
    style NPM fill:#d4d4d4
    style Registry fill:#d4d4d4
```

The documentation explains the monorepo structure with separate core and CLI packages, both published to NPM after TypeScript compilation. The sandbox image is published separately to a container registry.

**Sources:** [website/content/de/deployment.md:87-111]()

### Release Process

```mermaid
graph TD
    subgraph "GitHub Actions Workflow"
        Trigger["Push to main branch"]
        Build["1. Build NPM Packages<br/>tsc compilation"]
        Publish["2. Publish to NPM<br/>Artifact Registry"]
        Release["3. Create GitHub Release<br/>Bundled assets"]
    end
    
    subgraph "Build Variants"
        NPMVariant["NPM Build<br/>tsc -> dist/"]
        GitHubVariant["GitHub npx Build<br/>esbuild -> bundle<br/>(via prepare script)"]
    end
    
    Trigger --> Build
    Build --> Publish
    Publish --> Release
    
    Build --> NPMVariant
    Release --> GitHubVariant
    
    style Trigger fill:#d4d4d4
```

The documentation describes an automated release process through GitHub Actions that handles building, publishing to NPM, and creating GitHub releases. The `prepare` script in `package.json` handles dynamic bundling for direct GitHub execution.

**Sources:** [website/content/de/deployment.md:112-118]()

### Sandbox Deployment Details

The documentation provides specific guidance for sandbox deployment modes:

**Docker/Podman Container Execution:**
- Direct registry execution: `docker run --rm -it ghcr.io/qwenlm/qwen-code:0.0.11`
- Local CLI with sandbox flag: `qwen --sandbox -y -p "your prompt"`
- Custom Dockerfile support: `.qwen/sandbox.Dockerfile` can extend base image

**macOS Seatbelt Profiles:**
- `SEATBELT_PROFILE=permissive-open` (default): Restricts writes to project folder
- `SEATBELT_PROFILE=strict`: Deny-by-default policy
- Custom profiles: `.qwen/sandbox-macos-<name>.sb`

**Sources:** [website/content/de/deployment.md:36-52](), [website/content/de/cli/configuration.md:502-534]()

## Troubleshooting Documentation

### Common Error Categories

```mermaid
graph TD
    subgraph "Authentication Errors"
        TLSError["UNABLE_TO_GET_ISSUER_CERT_LOCALLY"]
        Solution1["Set NODE_EXTRA_CA_CERTS<br/>to corporate CA cert"]
    end
    
    subgraph "Installation Errors"
        NotFound["Command not found"]
        ModuleError["MODULE_NOT_FOUND"]
        Solution2["Check PATH<br/>Reinstall globally<br/>npm install"]
    end
    
    subgraph "Runtime Errors"
        PermissionDenied["Permission denied<br/>Operation not permitted"]
        CIMode["Not entering interactive mode"]
        DebugMode["DEBUG mode not working"]
        Solution3["Check sandbox config<br/>Unset CI_ vars<br/>Use .qwen/.env"]
    end
    
    subgraph "Server Errors"
        PortInUse["EADDRINUSE"]
        Solution4["Stop conflicting process<br/>Change MCP server port"]
    end
    
    TLSError --> Solution1
    NotFound --> Solution2
    ModuleError --> Solution2
    
    PermissionDenied --> Solution3
    CIMode --> Solution3
    DebugMode --> Solution3
    
    PortInUse --> Solution4
```

The troubleshooting documentation organizes errors by category with concrete solutions. Each error includes cause analysis and step-by-step remediation.

**Sources:** [website/content/en/troubleshooting.md:10-66]()

### Exit Code Reference

```mermaid
graph LR
    subgraph "Fatal Error Exit Codes"
        E41["41: FatalAuthenticationError<br/>Authentication process error"]
        E42["42: FatalInputError<br/>Invalid input (non-interactive)"]
        E44["44: FatalSandboxError<br/>Sandbox environment error"]
        E52["52: FatalConfigError<br/>Invalid settings.json"]
        E53["53: FatalTurnLimitedError<br/>Max turns reached (non-interactive)"]
    end
    
    subgraph "Use Cases"
        Scripting["Scripting & Automation<br/>Exit code handling"]
        CI["CI/CD Pipeline<br/>Error detection"]
    end
    
    E41 --> Scripting
    E42 --> Scripting
    E44 --> Scripting
    E52 --> Scripting
    E53 --> Scripting
    
    Scripting --> CI
```

The documentation provides a formal exit code specification for programmatic error handling in scripts and automation contexts.

**Sources:** [website/content/en/troubleshooting.md:76-86]()

### Debugging Strategies

The documentation outlines debugging approaches by component:

**CLI Debugging:**
- Use `--verbose` flag for detailed output
- Check CLI logs in user configuration directory
- Examine exit codes for error classification

**Core Debugging:**
- Review server console output for stack traces
- Increase log verbosity in configuration
- Use Node.js debugging tools: `node --inspect`

**Tool Debugging:**
- Isolate failing tool with minimal command
- For `run_shell_command`: verify command works in shell directly
- For file system tools: check paths and permissions

**Pre-flight Validation:**
- Run `npm run preflight` before commits
- Catches formatting, linting, and type errors

**Sources:** [website/content/en/troubleshooting.md:88-106]()

### IDE Integration Issues

```mermaid
graph TD
    subgraph "IDE Companion Troubleshooting"
        Issue1["Companion not connecting"]
        
        Check1["Ensure single workspace folder"]
        Check2["Restart integrated terminal<br/>for env vars:<br/>QWEN_CODE_IDE_WORKSPACE_PATH<br/>QWEN_CODE_IDE_SERVER_PORT"]
        Check3["Container networking<br/>Verify host.docker.internal"]
        Check4["Reinstall companion<br/>/ide install"]
        Check5["Test with Command Palette<br/>Qwen Code: Run"]
    end
    
    Issue1 --> Check1
    Issue1 --> Check2
    Issue1 --> Check3
    Issue1 --> Check4
    Issue1 --> Check5
```

The documentation provides specific troubleshooting steps for IDE integration scenarios, including container-based development environments.

**Sources:** [website/content/en/troubleshooting.md:68-74]()

### FAQ Section

The documentation includes frequently asked questions with direct answers:

| Question | Answer |
|----------|--------|
| How to update Qwen Code? | Global: `npm install -g @qwen-code/qwen-code@latest`<br/>Source: `git pull && npm run build` |
| Where are config files? | User: `~/.qwen/settings.json`<br/>Project: `./.qwen/settings.json` |
| Why no cached token counts? | Only available for API key users, not OAuth users |

**Sources:** [website/content/en/troubleshooting.md:17-30]()

## Example Usage Documentation

### Proxy Script Example

The documentation includes a complete example proxy script demonstrating sandbox network control:

```mermaid
graph LR
    subgraph "Example Proxy Script"
        Script["scripts/example-proxy.js<br/>Node.js HTTP proxy"]
        
        Config["GEMINI_SANDBOX_PROXY_COMMAND<br/>env var configuration"]
        
        Whitelist["Allowed Domains:<br/>example.com<br/>googleapis.com<br/>Port 443 only"]
        
        Behavior["CONNECT request handling<br/>Approve/Deny based on whitelist<br/>TCP tunnel creation"]
    end
    
    Config --> Script
    Script --> Whitelist
    Script --> Behavior
    
    subgraph "Usage Pattern"
        SetEnv["Set GEMINI_SANDBOX_PROXY_COMMAND"]
        RunSandbox["Run with --sandbox flag"]
        TestCmd["Test: curl https://example.com"]
    end
    
    Behavior --> SetEnv
    SetEnv --> RunSandbox
    RunSandbox --> TestCmd
```

The proxy script example demonstrates:
- HTTP CONNECT method interception
- Domain whitelisting with wildcard support
- TCP tunnel creation for approved connections
- Error handling and logging
- Integration with sandbox mode via environment variable

**Sources:** [website/content/de/examples/proxy-script.md:1-81]()

The script listens on port 8877 and only allows HTTPS connections to specified domains, rejecting all other requests with appropriate HTTP status codes.

## File Filtering Documentation

### Ignore File Systems

```mermaid
graph TD
    subgraph "File Ignore Mechanisms"
        GitIgnore[".gitignore<br/>Git-based exclusion"]
        QwenIgnore[".qwenignore<br/>Qwen Code-specific exclusion"]
        
        Respected["fileFiltering.respectGitIgnore<br/>in settings.json"]
    end
    
    subgraph "Pattern Syntax"
        Empty["Empty lines / # comments<br/>(ignored)"]
        Glob["Glob patterns<br/>*, ?, []"]
        TrailingSlash["Trailing /<br/>(directories only)"]
        LeadingSlash["Leading /<br/>(anchored to file location)"]
        Negation["!<br/>(negates pattern)"]
    end
    
    subgraph "Affected Tools"
        ReadMany["read_many_files tool"]
        AtCommands["@ file completion"]
        Discovery["File discovery operations"]
    end
    
    Respected --> GitIgnore
    Respected --> QwenIgnore
    
    QwenIgnore --> Empty
    QwenIgnore --> Glob
    QwenIgnore --> TrailingSlash
    QwenIgnore --> LeadingSlash
    QwenIgnore --> Negation
    
    QwenIgnore --> ReadMany
    QwenIgnore --> AtCommands
    QwenIgnore --> Discovery
```

The documentation describes two complementary ignore systems: `.gitignore` (controlled by Git) and `.qwenignore` (Qwen Code-specific). Both follow standard gitignore syntax conventions.

**Sources:** [website/content/de/gemini-ignore.md:1-62](), [website/content/de/qwen-ignore.md:1-62]()

### Performance Optimization

The documentation provides a three-tier approach to file search performance issues:

1. **Use `.qwenignore`**: Exclude directories with many files (build artifacts, logs, `node_modules`)
2. **Disable fuzzy search**: Set `disableFuzzySearch: true` in `settings.json`
3. **Disable recursive search**: Set `enableRecursiveFileSearch: false` (requires full paths)

**Sources:** [website/content/de/cli/configuration.md:80-88]()

## Additional Documentation Components

### Shell History Management

The documentation specifies project-specific shell history storage to prevent cross-project contamination:

- Location: `~/.qwen/tmp/<project_hash>/shell_history`
- `<project_hash>`: Unique identifier derived from project root path
- Isolation prevents history conflicts between projects

**Sources:** [website/content/de/cli/configuration.md:311-318](), [website/content/fr/cli/configuration.md:297-303]()

### Usage Statistics Collection

The documentation transparently describes telemetry collection:

**Collected:**
- Tool call names, success/failure status, execution time
- Model used, request duration, success status
- Session configuration (enabled tools, approval mode)

**Not Collected:**
- Personally Identifiable Information (PII)
- Prompt content or model responses
- Code content or file paths
- User-specific data (names, emails, API keys)

Users can opt out via `usageStatisticsEnabled: false` in settings.

**Sources:** [website/content/de/cli/configuration.md:536-548]()

### Keyboard Shortcuts Reference

The documentation includes comprehensive keyboard shortcut tables organized by context (general, prompt, suggestions, radio select, IDE integration). This provides users with efficient CLI navigation patterns.

**Sources:** [website/content/de/keyboard-shortcuts.md:1-69]()

### Command Reference

The documentation maintains an extensive catalog of CLI commands including:

- Slash commands (`/`) for meta-level control
- At-commands (`@`) for file/directory inclusion
- Custom commands from TOML files
- Extension-provided commands

Each command is documented with description, usage syntax, and examples.

**Sources:** [website/content/de/cli/commands.md:1-457]()