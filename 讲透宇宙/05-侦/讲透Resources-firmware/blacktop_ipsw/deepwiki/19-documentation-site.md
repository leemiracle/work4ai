<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ipsw · page 19 Documentation Site · fetched 2026-11-16 -->

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [www/docs/getting-started/configuration.md](www/docs/getting-started/configuration.md)
- [www/docs/guides/dump_dsc_syms.md](www/docs/guides/dump_dsc_syms.md)
- [www/docs/guides/dump_syscalls.md](www/docs/guides/dump_syscalls.md)
- [www/docs/guides/gadget_search.md](www/docs/guides/gadget_search.md)
- [www/docs/guides/stub_islands.md](www/docs/guides/stub_islands.md)
- [www/docusaurus.config.js](www/docusaurus.config.js)
- [www/src/components/HomepageFeatures/index.tsx](www/src/components/HomepageFeatures/index.tsx)
- [www/src/css/custom.css](www/src/css/custom.css)
- [www/src/pages/index.module.css](www/src/pages/index.module.css)
- [www/src/pages/index.tsx](www/src/pages/index.tsx)
- [www/src/utils/prismLight.ts](www/src/utils/prismLight.ts)
- [www/static/img/golang.svg](www/static/img/golang.svg)

</details>



This page provides a high-level overview of the Docusaurus-based documentation website infrastructure for the `ipsw` project, serving as the parent guide for the documentation site's configuration, styling, search capabilities, API documentation, and deployment workflows. The site is hosted at `https://blacktop.github.io/ipsw` and provides comprehensive guides, CLI command references, API specs, and technical blog posts.

For detailed configurations, presets, sidebars, and content organization, see [Docusaurus Configuration and Structure](#19.1). For theme styling, Tailwind CSS, Radix UI components, and color modes, see [Theme, Styling, and UI Components](#19.2). For Algolia integration and search indexing details, see [Search Infrastructure](#19.3). For OpenAPI/Swagger integration and API documentation rendering, see [API Documentation with Redocusaurus](#19.4). For GitHub Pages deployment, CLI doc generation, and CI integration, see [Documentation Deployment](#19.5).

---

## Site Architecture Overview

The documentation site is a static site generator built on **Docusaurus 3.10.2** [www/package.json:17-17](), a modern documentation framework utilizing **React 19** [www/package.json:55-55](). The infrastructure integrates specialized rendering engines, search indexing, and OpenAPI support into a cohesive developer portal.

### System Mapping: Logic to Code

The following diagram maps high-level documentation concepts to the specific configuration entities and file structures in the `www` directory, bridging natural language spaces to code entities.

Title: Documentation System Mapping
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        UserDocs["User Guides & Manuals"]
        AutoCLI["CLI Command Reference"]
        RestAPI["REST API Specification"]
        DevBlog["Technical Blog"]
        EntBrowser["Entitlements Browser"]
    end

    subgraph "Code_Entity_Space"
        DocusaurusConfig["docusaurus.config.js"]
        SidebarConfig["sidebars.js"]
        
        subgraph "Content_Providers"
            DocsDir["docs/guides/"]
            CLIDir["docs/cli/"]
            APISpec["api/swagger.json"]
            BlogDir["blog/"]
            EntPage["src/pages/entitlements.tsx"]
        end

        subgraph "Rendering_Engines"
            ClassicPreset["@docusaurus/preset-classic"]
            RedocPlugin["redocusaurus"]
            MermaidTheme["@docusaurus/theme-mermaid"]
        end
    end

    UserDocs -.-> DocsDir
    AutoCLI -.-> CLIDir
    RestAPI -.-> APISpec
    DevBlog -.-> BlogDir
    EntBrowser -.-> EntPage

    DocsDir --> SidebarConfig
    CLIDir --> SidebarConfig
    
    SidebarConfig --> DocusaurusConfig
    APISpec --> RedocPlugin
    
    RedocPlugin --> DocusaurusConfig
    ClassicPreset --> DocusaurusConfig
    MermaidTheme --> DocusaurusConfig
    EntPage --> DocusaurusConfig
```

Sources: [www/docusaurus.config.js:13-114](), [www/package.json:16-25](), [www/package.json:57-57]()

---

## Infrastructure Components

The documentation site integrates multiple specialized subsystems to support discovery, interactive API exploration, and rich formatting.

### Search Infrastructure
Full-text search across all guides and references is powered by **Algolia DocSearch** [www/docusaurus.config.js:141-145](). The client-side integration connects via application identifiers, search-only API keys, and dedicated index configurations [www/docusaurus.config.js:142-144](). For details on index scraping and synchronization, see [Search Infrastructure](#19.3).

### API Documentation
The `ipswd` REST API specification is rendered using **Redocusaurus**, which ingests `api/swagger.json` and generates an interactive API explorer at the `/api/` route [www/docusaurus.config.js:90-113](). For configuration specifics, see [API Documentation with Redocusaurus](#19.4).

### UI, Theming, and Entitlements
Styling is managed via **Tailwind CSS** [www/package.json:68-68](), paired with **Radix UI** primitives for accessible interactive components [www/package.json:26-48](). Syntax highlighting uses customized **Prism** themes to support specialized assembly and compiler formats (`armasm`, `llvm`) [www/docusaurus.config.js:135-140](). Additionally, the site hosts an interactive entitlements browser backed by **Supabase** (`@supabase/supabase-js`) [www/package.json:49-49](). For theme customization details, see [Theme, Styling, and UI Components](#19.2).

### Deployment Pipeline
The site build process relies on `pnpm` package management to execute static generation and deployment to **GitHub Pages** under the `blacktop` organization [www/docusaurus.config.js:19-27](), [www/package.json:8-8](), [www/package.json:72-110](). For CI/CD automation specifics, see [Documentation Deployment](#19.5).

Sources: [www/docusaurus.config.js:90-145](), [www/package.json:26-68]()

---

## Content and Navigation

Navigation trees are governed by `sidebars.js`, grouping core materials into structured guides, autogenerated CLI references, and REST endpoints [www/docusaurus.config.js:58-58](), [www/docusaurus.config.js:156-200]().

### Core Documentation Sections

| Section | Code Source | Description |
| :--- | :--- | :--- |
| **Guides** | `www/docs/guides/` | Core tutorials and technical documentation [www/docusaurus.config.js:209-210](). |
| **CLI** | `www/docs/cli/` | Autogenerated reference documentation for all `ipsw` subcommands [www/docusaurus.config.js:166-168](), [www/docusaurus.config.js:213-214](). |
| **API** | `www/api/` | Interactive OpenAPI specs rendered via Redoc [www/docusaurus.config.js:99-99](), [www/docusaurus.config.js:170-174](). |
| **Entitlements** | `/entitlements` | Specialized browser interface for binary entitlements [www/docusaurus.config.js:176-176](). |
| **Blog** | `www/blog/` | Deep-dive engineering posts and release logs [www/docusaurus.config.js:64-70](). |

### Dependency Stack Architecture

This diagram maps the core software dependencies defined in `package.json` to their respective functional domains within the documentation application.

Title: Documentation Dependency Stack
```mermaid
graph LR
    subgraph "Core_Engine"
        DocCore["@docusaurus/core"]
        React["react v19"]
    end

    subgraph "UI_Framework"
        Radix["@radix-ui/react-*"]
        Tailwind["tailwindcss"]
        Lucide["lucide-react"]
    end

    subgraph "Specialized_Docs"
        Redoc["redocusaurus"]
        Mermaid["@docusaurus/theme-mermaid"]
        Prism["prism-react-renderer"]
    end

    subgraph "Search_And_Data"
        Algolia["@docusaurus/theme-search-algolia"]
        SupabaseJS["@supabase/supabase-js"]
    end

    DocCore --> React
    Tailwind --> Radix
    Redoc --> Prism
    DocCore --> Algolia
    SupabaseJS -.-> Radix
```

Sources: [www/package.json:16-59](), [www/docusaurus.config.js:13-52]()

---

## Child Pages

- [Docusaurus Configuration and Structure](#19.1) — Explain Docusaurus setup, presets, plugins, sidebars, and content organization
- [Theme, Styling, and UI Components](#19.2) — Detail theme configuration, Tailwind CSS, Radix UI components, and color modes
- [Search Infrastructure](#19.3) — Explain Algolia integration, scraper configuration, and search indexing
- [API Documentation with Redocusaurus](#19.4) — Detail OpenAPI/Swagger integration and API documentation rendering
- [Documentation Deployment](#19.5) — Explain GitHub Pages deployment, CLI doc generation, build process, and CI integration

---

