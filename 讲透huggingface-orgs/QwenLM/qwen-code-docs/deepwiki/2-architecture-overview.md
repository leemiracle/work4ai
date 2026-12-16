<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code-docs · page 2 Architecture Overview · fetched 2026-11-18 -->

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

