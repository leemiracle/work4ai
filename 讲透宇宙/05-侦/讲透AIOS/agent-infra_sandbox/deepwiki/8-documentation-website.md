<!-- source: DeepWiki mcp.deepwiki.com · repo agent-infra/sandbox · page 8 Documentation Website · fetched 2026-11-16 -->

# Documentation Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pnpm-lock.yaml](pnpm-lock.yaml)
- [website/docs/en/api/index.tsx](website/docs/en/api/index.tsx)
- [website/docs/zh/api/index.tsx](website/docs/zh/api/index.tsx)
- [website/i18n.json](website/i18n.json)
- [website/package.json](website/package.json)
- [website/rspress.config.ts](website/rspress.config.ts)
- [website/theme/index.tsx](website/theme/index.tsx)

</details>



The AIO Sandbox documentation website is a static site built with Rspress v2.0.0-beta.35, accessible at https://sandbox.agent-infra.com. The system combines markdown-based content with React components to deliver both prose documentation and an interactive OpenAPI reference powered by Scalar.

**Sources:** [website/rspress.config.ts:18-149](), [website/package.json:1-34]()

## Architecture Overview

The documentation system consists of four primary subsystems documented in the following pages:

- **[Website Architecture](#8.1)**: Rspress configuration, plugin ecosystem, and build pipeline.
- **[API Reference UI](#8.2)**: Scalar API Reference React integration for interactive OpenAPI documentation.
- **[Content Processing Pipeline](#8.3)**: Markdown-to-React transformation with Shiki syntax highlighting and transformers.
- **[Internationalization](#8.4)**: Multi-language support system for English and Chinese locales.

## Core Technology Stack

The documentation website is built on the following foundation:

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| Static Site Generator | Rspress | 2.0.0-beta.35 | Markdown-to-static-site transformation |
| Build System | Rsbuild | via Rspress | Build orchestration and bundling |
| UI Framework | React | 19.2.14 | Component rendering |
| API Documentation | Scalar API Reference | 0.8.6 | Interactive OpenAPI viewer |
| Syntax Highlighting | Shiki | via Rspress | Code block highlighting |

**Sources:** [website/package.json:13-33](), [pnpm-lock.yaml:45-98]()

## System Component Diagram

**Diagram: Documentation Website Build and Runtime Architecture**

```mermaid
graph TB
    subgraph "Source_Files"
        MD_EN["docs/en/*.md"]
        MD_ZH["docs/zh/*.md"]
        API_COMP["docs/en/api/index.tsx<br/>docs/zh/api/index.tsx"]
        RSPRESS_CFG["rspress.config.ts"]
        I18N_JSON["i18n.json"]
        PUBLIC["public/index.html<br/>public/aio-icon.png"]
    end
    
    subgraph "Build_Pipeline"
        RSPRESS["@rspress/core<br/>defineConfig()"]
        SHIKI["Shiki<br/>syntax highlighting"]
        TRANSFORMERS["@shikijs/transformers<br/>code annotations"]
        RSBUILD["Rsbuild<br/>asset bundling"]
        PLUGINS["Plugins:<br/>pluginTwoslash()<br/>pluginSitemap()<br/>pluginLlms()<br/>pluginSass()<br/>pluginGoogleAnalytics()"]
    end
    
    subgraph "Runtime_Components"
        THEME["@rspress/theme-default"]
        SCALAR["ApiReferenceReact<br/>from @scalar/api-reference-react"]
        OPENAPI_SPEC["/v1/openapi.json<br/>from sandbox container"]
        USE_DARK["useDark() hook"]
        USE_I18N["useI18n() hook"]
    end
    
    subgraph "Output"
        DOC_BUILD["doc_build/<br/>static HTML/CSS/JS"]
        SITEMAP["sitemap.xml"]
    end
    
    MD_EN --> RSPRESS
    MD_ZH --> RSPRESS
    API_COMP --> RSPRESS
    RSPRESS_CFG --> RSPRESS
    I18N_JSON --> RSPRESS
    PUBLIC --> RSPRESS
    
    RSPRESS --> SHIKI
    SHIKI --> TRANSFORMERS
    TRANSFORMERS --> RSBUILD
    RSPRESS --> PLUGINS
    PLUGINS --> RSBUILD
    
    RSBUILD --> DOC_BUILD
    PLUGINS --> SITEMAP
    
    DOC_BUILD --> THEME
    DOC_BUILD --> SCALAR
    SCALAR -. "fetches" .-> OPENAPI_SPEC
    THEME --> USE_DARK
    THEME --> USE_I18N
```

**Sources:** [website/rspress.config.ts:20-83](), [website/docs/en/api/index.tsx:5-65](), [website/package.json:13-33]()

## Build Pipeline Flow

**Diagram: Source-to-Deployment Pipeline**

```mermaid
graph LR
    subgraph "Development"
        EDIT["Edit Markdown<br/>docs/en/*.md<br/>docs/zh/*.md"]
        DEV_SERVER["npm run dev<br/>rspress dev"]
        HOT_RELOAD["Hot Module<br/>Replacement"]
    end
    
    subgraph "Build_Process"
        BUILD_CMD["npm run build<br/>rspress build"]
        HIGHLIGHT["Syntax Highlighting<br/>Shiki + transformers"]
        BUNDLE["Asset Bundling<br/>Rsbuild"]
    end
    
    subgraph "Output_Artifacts"
        STATIC_HTML["Static HTML files<br/>doc_build/*.html"]
        STATIC_JS["JavaScript bundles<br/>doc_build/static/js"]
        SITEMAP_XML["SEO sitemap<br/>doc_build/sitemap.xml"]
    end
    
    subgraph "Deployment"
        PREVIEW["npm run preview<br/>rspress preview"]
        HOSTING["Static Hosting<br/>sandbox.agent-infra.com"]
    end
    
    EDIT --> DEV_SERVER
    DEV_SERVER --> HOT_RELOAD
    HOT_RELOAD --> EDIT
    
    EDIT --> BUILD_CMD
    BUILD_CMD --> HIGHLIGHT
    HIGHLIGHT --> BUNDLE
    
    BUNDLE --> STATIC_HTML
    BUNDLE --> STATIC_JS
    BUNDLE --> SITEMAP_XML
    
    STATIC_HTML --> PREVIEW
    PREVIEW --> HOSTING
```

**Sources:** [website/package.json:5-12](), [website/rspress.config.ts:18-64]()

## Directory Structure

The documentation source files follow a hierarchical structure with locale-specific branches:

```
website/
├── docs/
│   ├── en/                      # English documentation
│   │   ├── api/
│   │   │   ├── index.tsx        # Scalar API Reference component
│   │   │   └── index.scss       # Custom styling
│   │   └── index.md             # Homepage
│   └── zh/                      # Chinese documentation
│       ├── api/
│       │   └── index.tsx        # Reuses EN component
│       └── index.md
├── theme/
│   ├── index.tsx                # Theme customization & LLM buttons
│   └── components/
│       └── HomeLayout.tsx       # Custom homepage layout
├── rspress.config.ts            # Main configuration
├── package.json                 # Dependencies
├── i18n.json                    # Shared translations
└── doc_build/                   # Build output (generated)
```

**Sources:** [website/rspress.config.ts:21-31](), [website/docs/en/api/index.tsx:1-65](), [website/theme/index.tsx:1-45]()

## Key Configuration File

The `rspress.config.ts` file controls all aspects of the documentation system:

**Diagram: Configuration Structure**

```mermaid
graph TB
    subgraph "rspress_config_ts"
        DEFINE["defineConfig()"]
        
        subgraph "Basic_Settings"
            ROOT["root: docs"]
            LANG["lang: 'en'"]
            TITLE["title: 'AIO Sandbox'"]
            OUT["outDir: 'doc_build'"]
        end
        
        subgraph "Markdown_Config"
            SHIKI["shiki: { transformers, langAlias }"]
        end
        
        subgraph "Plugins_Array"
            P_TWOSLASH["pluginTwoslash()"]
            P_SITEMAP["pluginSitemap()"]
            P_LLMS["pluginLlms()"]
        end
        
        subgraph "Builder_Config"
            P_SASS["pluginSass()"]
            P_GA["pluginGoogleAnalytics()"]
            P_OG["pluginOpenGraph()"]
        end
        
        subgraph "Locales_Array"
            LOC_EN["en: English"]
            LOC_ZH["zh: 简体中文"]
        end
    end
    
    DEFINE --> Basic_Settings
    DEFINE --> Markdown_Config
    DEFINE --> Plugins_Array
    DEFINE --> Builder_Config
    DEFINE --> Locales_Array
```

**Sources:** [website/rspress.config.ts:20-149]()

### Core Configuration Properties

| Property | Value | Purpose |
|----------|-------|---------|
| `root` | `path.join(__dirname, 'docs')` | Source directory for markdown files [website/rspress.config.ts:21]() |
| `outDir` | `'doc_build'` | Build output directory [website/rspress.config.ts:64]() |
| `themeDir` | `path.join(__dirname, 'theme')` | Custom theme components directory [website/rspress.config.ts:31]() |
| `markdown.shiki` | `transformers: [...]` | Code block highlighting logic [website/rspress.config.ts:36-50]() |
| `locales` | `en`, `zh` | Multi-language support configuration [website/rspress.config.ts:84-97]() |

**Sources:** [website/rspress.config.ts:21-97]()

## NPM Scripts

The documentation build and development workflow is managed through npm scripts:

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `rspress dev` | Start development server with hot reload [website/package.json:8]() |
| `build` | `rspress build` | Generate production-ready static site to `doc_build/` [website/package.json:6]() |
| `preview` | `rspress preview` | Preview production build locally [website/package.json:10]() |
| `format` | `prettier --write .` | Format all files with Prettier [website/package.json:9]() |
| `check` | `biome check --write` | Lint and auto-fix code with Biome [website/package.json:7]() |

**Sources:** [website/package.json:5-12]()

## Plugin System

The documentation website extends Rspress functionality through integrated plugins:

**Diagram: Plugin Architecture**

```mermaid
graph TB
    subgraph "Rspress_Plugins"
        P_TWOSLASH["pluginTwoslash()"]
        P_SITEMAP["pluginSitemap()"]
        P_LLMS["pluginLlms()"]
    end
    
    subgraph "Rsbuild_Plugins"
        P_SASS["pluginSass()"]
        P_GA["pluginGoogleAnalytics()"]
        P_OG["pluginOpenGraph()"]
        P_SVGR["pluginSvgr()"]
    end
    
    subgraph "Core_System"
        RSPRESS["defineConfig()"]
        BUILDER["builderConfig"]
    end
    
    P_TWOSLASH --> RSPRESS
    P_SITEMAP --> RSPRESS
    P_LLMS --> RSPRESS
    
    P_SASS --> BUILDER
    P_GA --> BUILDER
    P_OG --> BUILDER
    P_SVGR --> BUILDER
    
    BUILDER --> RSPRESS
```

**Sources:** [website/rspress.config.ts:55-82](), [website/package.json:21-32]()

## Subsystem Details

For detailed technical information on specific subsystems, refer to the following pages:

- **[Website Architecture](#8.1)**: Deep dive into Rspress configuration, custom theme layouts in `website/theme/index.tsx`, and build pipeline implementation.
- **[API Reference UI](#8.2)**: Technical details of the `ApiReferenceReact` integration in `website/docs/en/api/index.tsx`, including Scalar configuration and OpenAPI spec consumption.
- **[Content Processing Pipeline](#8.3)**: In-depth explanation of markdown processing with Shiki syntax highlighting, transformers (diff, highlight, focus), and language aliasing defined in `rspress.config.ts`.
- **[Internationalization](#8.4)**: Complete documentation of the i18n system supporting English and Chinese, including `i18n.json` mappings and locale-specific metadata.

**Sources:** [website/rspress.config.ts:1-149](), [website/docs/en/api/index.tsx:1-65](), [website/i18n.json:1-54]()

---

