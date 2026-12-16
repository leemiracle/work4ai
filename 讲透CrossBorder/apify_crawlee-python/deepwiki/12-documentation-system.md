<!-- source: DeepWiki mcp.deepwiki.com · repo apify/crawlee-python · page 12 Documentation System · fetched 2026-11-17 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/proxy_management.mdx](docs/guides/proxy_management.mdx)
- [website/build_api_reference.sh](website/build_api_reference.sh)
- [website/docusaurus.config.js](website/docusaurus.config.js)
- [website/package.json](website/package.json)
- [website/pnpm-lock.yaml](website/pnpm-lock.yaml)
- [website/pnpm-workspace.yaml](website/pnpm-workspace.yaml)
- [website/src/components/LLMButtons.jsx](website/src/components/LLMButtons.jsx)
- [website/src/css/custom.css](website/src/css/custom.css)

</details>



## Purpose and Scope

The Documentation System encompasses the infrastructure, tools, and processes used to generate, build, and publish the Crawlee Python documentation website. This includes the Docusaurus-based static site generator, API documentation extraction from Python docstrings, content management, and integrations with external services for search, analytics, and user support.

For details on the Docusaurus website configuration and features, see [Documentation Website](#12.1). For the API documentation generation pipeline, see [API Documentation Generation](#12.2).

## Architecture Overview

The documentation system is built on **Docusaurus v3**, a modern static website generator, with custom plugins and configurations tailored for Python API documentation. The system transforms multiple content sources into a unified documentation website.

```mermaid
graph TB
    subgraph "Content Sources"
        MDDocs["Markdown Documentation<br/>docs/"]
        PyDocstrings["Python Docstrings<br/>src/crawlee/"]
        Changelog["CHANGELOG.md"]
        Examples["Code Examples"]
    end
    
    subgraph "Build Pipeline"
        Pydoc["pydoc-markdown<br/>API extraction"]
        TypeDocAPI["@apify/docusaurus-plugin-typedoc-api<br/>API rendering"]
        Docusaurus["Docusaurus Core<br/>Static site generation"]
        ModuleShortcuts["generate_module_shortcuts.py<br/>Import mapping"]
    end
    
    subgraph "External Integrations"
        Algolia["Algolia Search<br/>appId: 5JC94MPMLY"]
        Segment["Segment Analytics<br/>Event tracking"]
        Intercom["Intercom Messenger<br/>app_id: kod1r788"]
        GTM["Google Tag Manager<br/>GTM-5P7MCS7"]
        LLMsTxt["@signalwire/docusaurus-plugin-llms-txt<br/>AI Indexing"]
    end
    
    subgraph "Output"
        StaticSite["Static Website<br/>.docusaurus/build/"]
        GHPages["GitHub Pages<br/>crawlee.dev/python/"]
    end
    
    MDDocs --> Docusaurus
    PyDocstrings --> ModuleShortcuts
    ModuleShortcuts --> Pydoc
    Pydoc --> TypeDocAPI
    TypeDocAPI --> Docusaurus
    Changelog --> Docusaurus
    Examples --> Docusaurus
    
    Docusaurus --> StaticSite
    StaticSite --> GHPages
    
    GHPages --> Algolia
    GHPages --> Segment
    GHPages --> Intercom
    GHPages --> GTM
    GHPages --> LLMsTxt
```

**Sources:** [website/docusaurus.config.js:1-426](), [website/package.json:1-63](), [website/build_api_reference.sh:1-4]()

## Core Components

### Docusaurus Configuration

The documentation site is configured through `docusaurus.config.js`, which defines the site structure, plugins, themes, and external integrations.

| Configuration Area | Key Settings | Purpose |
|-------------------|--------------|---------|
| Site Metadata | `title`, `url`, `baseUrl`, `organizationName` | Basic site identity and URL structure |
| Build Settings | `onBrokenLinks: 'throw'`, `markdown.mermaid: true` | Quality control and feature enablement |
| Preset | `@docusaurus/preset-classic` | Core documentation features |
| Plugins | `@apify/docusaurus-plugin-typedoc-api`, `docusaurus-gtm-plugin`, `@signalwire/docusaurus-plugin-llms-txt` | API docs, analytics, AI indexing |
| Theme | `@docusaurus/theme-mermaid` | Diagram rendering support |

**Sources:** [website/docusaurus.config.js:36-100](), [website/docusaurus.config.js:103-179]()

### Build Scripts

The `package.json` defines npm scripts for building and serving documentation:

```mermaid
graph LR
    subgraph "Development Scripts"
        Start["start<br/>Full rebuild + dev server"]
        StartFast["start:fast<br/>Fast mode with CRAWLEE_DOCS_FAST=1"]
    end
    
    subgraph "Production Scripts"
        Build["build<br/>Production build<br/>16GB heap"]
        Deploy["deploy<br/>GitHub Pages deployment"]
    end
    
    subgraph "Preprocessing"
        CleanDocusaurus["rimraf .docusaurus<br/>directory"]
        GenShortcuts["python generate_module_shortcuts.py"]
    end
    
    CleanDocusaurus --> Start
    CleanDocusaurus --> Build
    GenShortcuts --> Start
    GenShortcuts --> Build
    
    Build --> Deploy
```

**Sources:** [website/package.json:4-16]()

### Module Shortcuts Generation

Before API documentation generation, the `build_api_reference.sh` script invokes a Python script to generate module shortcuts:

```bash
# Generate import shortcuts from the modules
python generate_module_shortcuts.py
```

This creates `module_shortcuts.json`, which maps public API symbols to their source locations, enabling cleaner import paths in documentation.
The `pythonOptions.moduleShortcutsPath` in `docusaurus.config.js` points to this generated file [website/docusaurus.config.js:119]().

**Sources:** [website/build_api_reference.sh:1-4](), [website/docusaurus.config.js:118-120]()

## Content Organization

### Documentation Structure

```mermaid
graph TB
    WebsiteDir["website/"]
    
    subgraph "Documentation Sources"
        DocsDir["../docs/<br/>Markdown guides"]
        SrcDir["../src/crawlee/<br/>Python source with docstrings"]
    end
    
    subgraph "Build Configuration"
        DocusaurusConfig["docusaurus.config.js"]
        Sidebars["sidebars.js"]
        ModuleShortcuts["module_shortcuts.json"]
    end
    
    subgraph "Custom Components"
        CSS["src/css/custom.css"]
        Plugins["src/plugins/"]
        RoaLoader["roa-loader/<br/>Runnable code blocks"]
        ApiLink["src/components/ApiLink.jsx"]
        RunnableCodeBlock["src/components/RunnableCodeBlock.jsx"]
    end
    
    WebsiteDir --> DocsDir
    WebsiteDir --> SrcDir
    WebsiteDir --> DocusaurusConfig
    WebsiteDir --> Sidebars
    WebsiteDir --> ModuleShortcuts
    WebsiteDir --> CSS
    WebsiteDir --> Plugins
    WebsiteDir --> RoaLoader
    WebsiteDir --> ApiLink
    WebsiteDir --> RunnableCodeBlock
```

The documentation content is divided into:

- **Guides and Tutorials**: Markdown files in `../docs/` directory, processed by Docusaurus [website/docusaurus.config.js:90-95]().
- **API Reference**: Extracted from Python docstrings in `../src/crawlee/` via the `@apify/docusaurus-plugin-typedoc-api` plugin [website/docusaurus.config.js:110-120]().
- **Changelog**: The root `CHANGELOG.md` is copied to `docs/changelog.md` as part of the build process.
- **Examples**: Code examples are embedded in markdown files using `roa-loader` and `RunnableCodeBlock` [docs/guides/proxy_management.mdx:11-19]().

**Sources:** [website/docusaurus.config.js:90-95](), [website/docusaurus.config.js:110-120](), [docs/guides/proxy_management.mdx:11-19]()

## API Documentation Pipeline

The API documentation is generated using a custom plugin that extracts Python docstrings and renders them as structured API pages.

### TypeDoc API Plugin Configuration

```javascript
[
    '@apify/docusaurus-plugin-typedoc-api',
    {
        projectRoot: '.',
        changelogs: false,
        readmes: false,
        packages: [{ path: '.' }],
        typedocOptions: {
            excludeExternals: false,
        },
        sortSidebar: groupSort,  // Custom sorting function
        routeBasePath: 'api',
        python: true,
        pythonOptions: {
            pythonModulePath: path.join(__dirname, '../src/crawlee'),
            moduleShortcutsPath: path.join(__dirname, 'module_shortcuts.json'),
        },
    },
]
```

The plugin groups API documentation into categories defined in `GROUP_ORDER` [website/docusaurus.config.js:6-26]():

| Group | Content |
|-------|---------|
| Autoscaling | `AutoscaledPool`, `SystemStatus`, etc. |
| Browser management | `BrowserPool`, `PlaywrightBrowserPlugin`, etc. |
| Configuration | `Configuration`, service locator |
| Crawlers | `BasicCrawler`, `PlaywrightCrawler`, etc. |
| HTTP clients | HTTP client implementations |
| Session management | `SessionPool`, `ProxyConfiguration` |
| Storage clients | Storage backend implementations |
| Storages | `RequestQueue`, `Dataset`, `KeyValueStore` |

**Sources:** [website/docusaurus.config.js:6-32](), [website/docusaurus.config.js:104-120]()

## External Service Integrations

### Search Integration

**Algolia DocSearch** provides full-text search across documentation. The configuration for Algolia is typically found in `docusaurus.config.js` within the `themeConfig.algolia` object.

### Analytics and User Engagement

The documentation integrates multiple tracking and support services:

```mermaid
graph TB
    subgraph "Visitor Interactions"
        PageView["Page View"]
        Search["Search Query"]
        Click["Navigation Click"]
    end
    
    subgraph "Analytics Services"
        Segment["Segment Analytics<br/>docusaurus-plugin-segment"]
        GTM["Google Tag Manager<br/>docusaurus-gtm-plugin<br/>ID: GTM-5P7MCS7"]
        LLMsTxt["@signalwire/docusaurus-plugin-llms-txt<br/>AI Indexing"]
    end
    
    subgraph "User Support"
        Intercom["Intercom Messenger<br/>app_id: kod1r788<br/>api_base: api-iam.intercom.io"]
    end
    
    PageView --> Segment
    PageView --> GTM
    Search --> Segment
    Click --> Segment
    
    PageView --> Intercom
    PageView --> LLMsTxt
```

#### Segment Plugin

A custom Docusaurus plugin tracks page views and routes them to Segment. The plugin is enabled in `docusaurus.config.js` [website/docusaurus.config.js:230-235]().

#### Intercom Integration

Intercom messenger is injected via head tags for live chat support, configured in `docusaurus.config.js` [website/docusaurus.config.js:54-66]().

```javascript
headTags: [
    {
        tagName: 'script',
        innerHTML: `window.intercomSettings={api_base:"https://api-iam.intercom.io",app_id:"kod1r788"};`,
        attributes: {},
    },
    {
        tagName: 'script',
        innerHTML: `(function(){var w=window;var ic=w.Intercom;if(typeof ic==="function"){ic('reattach_activator');ic('update',w.intercomSettings);}else{var d=document;var i=function(){i.c(arguments);};i.q=[];i.c=function(args){i.q.push(args);};w.Intercom=i;var l=function(){var s=d.createElement('script');s.type='text/javascript';s.async=true;s.src='https://widget.intercom.io/widget/kod1r788';var x=d.getElementsByTagName('script')[0];x.parentNode.insertBefore(s,x);};if(document.readyState==='complete'){l();}else if(w.attachEvent){w.attachEvent('onload',l);}else{w.addEventListener('load',l,false);}}})()`,
        attributes: {},
    },
]
```

**Sources:** [website/docusaurus.config.js:54-66]()

#### LLM Text Plugin

The `@signalwire/docusaurus-plugin-llms-txt` plugin is used to enable AI indexing of the documentation content. It is configured to include full text and exclude API routes from indexing [website/docusaurus.config.js:163-178](). This plugin also powers the "Copy for LLM" and "Open in ChatGPT/Claude/Perplexity" buttons [website/src/components/LLMButtons.jsx:29-73]().

**Sources:** [website/docusaurus.config.js:163-178](), [website/src/components/LLMButtons.jsx:29-73]()

## Build Process

### Build Pipeline Flow

```mermaid
graph TB
    Start["Build Command<br/>pnpm build"]
    
    subgraph "Pre-build Steps"
        Clean["rimraf .docusaurus<br/>Clean previous build"]
        GenShortcuts["python generate_module_shortcuts.py"]
    end
    
    subgraph "Docusaurus Build"
        LoadPlugins["Load Plugins<br/>TypeDoc API, GTM, Segment, LLMsTxt, etc."]
        ProcessMD["Process Markdown<br/>Guides and examples"]
        ExtractAPI["Extract Python API<br/>via pydoc-markdown"]
        GeneratePages["Generate Static Pages"]
        ApplyTheme["Apply Theme & CSS"]
    end
    
    subgraph "Output"
        BuildDir["build/<br/>Static HTML, CSS, JS"]
    end
    
    Start --> Clean
    Clean --> GenShortcuts
    GenShortcuts --> LoadPlugins
    LoadPlugins --> ProcessMD
    LoadPlugins --> ExtractAPI
    ProcessMD --> GeneratePages
    ExtractAPI --> GeneratePages
    GeneratePages --> ApplyTheme
    ApplyTheme --> BuildDir
```

**Build Performance Optimizations:**

- Node heap size increased to 16GB: `--max_old_space_size=16000` [website/package.json:8]()
- Experimental faster mode available: `future.faster: true` [website/docusaurus.config.js:47]()
- Fast development mode: `CRAWLEE_DOCS_FAST=1 docusaurus start` [website/package.json:7]()

**Sources:** [website/package.json:6-9](), [website/docusaurus.config.js:47-53]()

## Styling and Customization

The documentation uses custom CSS to match Apify's design system, defined in `website/src/css/custom.css`.

### Color Scheme

```css
:root {
    --ifm-color-primary: #1672eb;
    --ifm-link-color: hsl(214, 84%, 50%);
    --ifm-navbar-background-color: #fff;
    --color-background: #fff;
    --color-text: #242836;
}

html[data-theme='dark'] {
    --ifm-navbar-background-color: #1a1b23;
    --ifm-background-color: #1a1b21;
    --ifm-color-primary: #5d9df1;
    --color-background: #1a1b21;
    --color-text: #f3f4fa;
}
```

**Sources:** [website/src/css/custom.css:1-40](), [website/src/css/custom.css:42-108]()

### Custom Features

- **Line Numbers**: Code blocks display line numbers for supported languages.
- **Runnable Code Blocks**: Custom `roa-loader` for executable examples [website/docusaurus.config.js:180-188](). These are used in guides like `proxy_management.mdx` [docs/guides/proxy_management.mdx:11-19]().
- **Search Styling**: Custom DocSearch modal styling matching design system [website/src/css/custom.css:127-170]().
- **Responsive Navigation**: Mobile-friendly navbar with sidebar [website/src/css/custom.css:187-251]().

**Sources:** [website/src/css/custom.css:1-963](), [website/docusaurus.config.js:180-188](), [docs/guides/proxy_management.mdx:11-19]()

## Deployment

The documentation is deployed to GitHub Pages at `https://crawlee.dev/python/` using the built-in Docusaurus deploy command:

```json
{
    "deploy": "rimraf .docusaurus && node --max_old_space_size=16000 node_modules/@docusaurus/core/bin/docusaurus.mjs deploy"
}
```

The deployment configuration specifies:
- **Organization**: `apify` [website/docusaurus.config.js:41]()
- **Repository**: `crawlee-python` [website/docusaurus.config.js:42]()
- **Base URL**: `/python/` [website/docusaurus.config.js:39]()
- **URL**: `https://crawlee.dev` [website/docusaurus.config.js:38]()

**Sources:** [website/package.json:14](), [website/docusaurus.config.js:38-42]()

## Dependencies

### Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `@docusaurus/core` | ^3.10.2 | Static site generator core |
| `@docusaurus/preset-classic` | ^3.10.2 | Standard documentation preset |
| `@docusaurus/theme-mermaid` | ^3.10.2 | Mermaid diagram rendering |
| `@apify/docusaurus-plugin-typedoc-api` | ^5.1.16 | Python API documentation |
| `@docusaurus/faster` | ^3.10.2 | Experimental build speed improvements |
| `@signalwire/docusaurus-plugin-llms-txt` | ^1.2.2 | AI indexing for LLMs |

**Sources:** [website/package.json:28-46](), [website/pnpm-lock.yaml:173-181]()

### Documentation Utilities

| Package | Purpose |
|---------|---------|
| `raw-loader` | Loads raw file content into modules, used for code examples [website/package.json:42]() |
| `unist-util-visit` | Utility for traversing ASTs, likely used in custom markdown plugins [website/package.json:45]()
| `rimraf` | Cross-platform tool for deleting files and folders [website/package.json:59]()
| `markdownlint-cli` | Linter for Markdown files [website/package.json:55]()
| `oxlint`, `oxfmt` | Code linting and formatting tools [website/package.json:21-24](), [website/package.json:57-58]()

**Sources:** [website/package.json:28-61]()

---

