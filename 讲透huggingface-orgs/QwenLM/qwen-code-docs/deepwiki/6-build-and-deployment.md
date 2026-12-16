<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code-docs · page 6 Build and Deployment · fetched 2026-11-18 -->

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

