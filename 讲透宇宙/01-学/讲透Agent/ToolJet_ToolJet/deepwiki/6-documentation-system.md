<!-- source: DeepWiki mcp.deepwiki.com · repo ToolJet/ToolJet · page 6 Documentation System · fetched 2026-11-13 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/data-sources/azureblob.md](docs/docs/data-sources/azureblob.md)
- [docs/docs/doc-home-page.mdx](docs/docs/doc-home-page.mdx)
- [docs/docs/getting-started/platform-overview.md](docs/docs/getting-started/platform-overview.md)
- [docs/docs/homePageData.js](docs/docs/homePageData.js)
- [docs/docs/homepage.css](docs/docs/homepage.css)
- [docs/docs/marketplace/marketplace_overview.md](docs/docs/marketplace/marketplace_overview.md)
- [docs/docs/marketplace/plugins/amazon-redshift.md](docs/docs/marketplace/plugins/amazon-redshift.md)
- [docs/docs/marketplace/plugins/github.md](docs/docs/marketplace/plugins/github.md)
- [docs/docs/marketplace/plugins/huggingface.md](docs/docs/marketplace/plugins/huggingface.md)
- [docs/docs/marketplace/plugins/openai.md](docs/docs/marketplace/plugins/openai.md)
- [docs/docs/marketplace/plugins/plivo.md](docs/docs/marketplace/plugins/plivo.md)
- [docs/docs/marketplace/plugins/prestodb.md](docs/docs/marketplace/plugins/prestodb.md)
- [docs/docs/marketplace/plugins/textract.md](docs/docs/marketplace/plugins/textract.md)
- [docs/docs/setup/upgrade-to-lts.md](docs/docs/setup/upgrade-to-lts.md)
- [docs/docusaurus.config.js](docs/docusaurus.config.js)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [docs/postcss.config.js](docs/postcss.config.js)
- [docs/sidebars.js](docs/sidebars.js)
- [docs/src/css/custom.css](docs/src/css/custom.css)
- [docs/src/pages/getting-started.png](docs/src/pages/getting-started.png)
- [docs/static/robots.txt](docs/static/robots.txt)
- [docs/tailwind.config.js](docs/tailwind.config.js)
- [docs/versioned_docs/version-2.50.0-LTS/data-sources/azureblob.md](docs/versioned_docs/version-2.50.0-LTS/data-sources/azureblob.md)
- [docs/versioned_docs/version-2.50.0-LTS/data-sources/google.sheets.md](docs/versioned_docs/version-2.50.0-LTS/data-sources/google.sheets.md)
- [docs/versioned_docs/version-2.50.0-LTS/doc-home-page.mdx](docs/versioned_docs/version-2.50.0-LTS/doc-home-page.mdx)
- [docs/versioned_docs/version-2.50.0-LTS/getting-started/platform-overview.md](docs/versioned_docs/version-2.50.0-LTS/getting-started/platform-overview.md)
- [docs/versioned_docs/version-2.50.0-LTS/homePageData.js](docs/versioned_docs/version-2.50.0-LTS/homePageData.js)
- [docs/versioned_docs/version-2.50.0-LTS/homepage.css](docs/versioned_docs/version-2.50.0-LTS/homepage.css)
- [docs/versioned_docs/version-2.50.0-LTS/marketplace/marketplace_overview.md](docs/versioned_docs/version-2.50.0-LTS/marketplace/marketplace_overview.md)
- [docs/versioned_docs/version-2.50.0-LTS/marketplace/plugins/amazon-redshift.md](docs/versioned_docs/version-2.50.0-LTS/marketplace/plugins/amazon-redshift.md)
- [docs/versioned_docs/version-2.50.0-LTS/marketplace/plugins/prestodb.md](docs/versioned_docs/version-2.50.0-LTS/marketplace/plugins/prestodb.md)
- [docs/versioned_docs/version-2.50.0-LTS/setup/upgrade-to-lts.md](docs/versioned_docs/version-2.50.0-LTS/setup/upgrade-to-lts.md)
- [docs/versioned_docs/version-3.0.0-LTS/data-sources/google.sheets.md](docs/versioned_docs/version-3.0.0-LTS/data-sources/google.sheets.md)
- [docs/versioned_docs/version-3.0.0-LTS/doc-home-page.mdx](docs/versioned_docs/version-3.0.0-LTS/doc-home-page.mdx)
- [docs/versioned_docs/version-3.0.0-LTS/getting-started/platform-overview.md](docs/versioned_docs/version-3.0.0-LTS/getting-started/platform-overview.md)
- [docs/versioned_docs/version-3.0.0-LTS/homePageData.js](docs/versioned_docs/version-3.0.0-LTS/homePageData.js)
- [docs/versioned_docs/version-3.0.0-LTS/homepage.css](docs/versioned_docs/version-3.0.0-LTS/homepage.css)
- [docs/versioned_docs/version-3.0.0-LTS/marketplace/marketplace_overview.md](docs/versioned_docs/version-3.0.0-LTS/marketplace/marketplace_overview.md)
- [docs/versioned_docs/version-3.0.0-LTS/marketplace/plugins/huggingface.md](docs/versioned_docs/version-3.0.0-LTS/marketplace/plugins/huggingface.md)
- [docs/versioned_docs/version-3.0.0-LTS/setup/upgrade-to-lts.md](docs/versioned_docs/version-3.0.0-LTS/setup/upgrade-to-lts.md)
- [docs/versioned_sidebars/version-2.50.0-LTS-sidebars.json](docs/versioned_sidebars/version-2.50.0-LTS-sidebars.json)
- [docs/versioned_sidebars/version-3.0.0-LTS-sidebars.json](docs/versioned_sidebars/version-3.0.0-LTS-sidebars.json)

</details>



This page describes the documentation system used by ToolJet to create, manage, and publish its comprehensive documentation. This document covers the structure, architecture, and workflows of the documentation system to help developers understand how to contribute to or maintain the ToolJet documentation.

## Overview

ToolJet uses Docusaurus 3.x, an open-source documentation website generator, to build and manage its documentation. The documentation is written in Markdown and MDX (Markdown with JSX) formats, organized in a structured directory system, and published to [docs.tooljet.ai](https://docs.tooljet.ai).

```mermaid
graph TD
    User(["User/Reader"]) -->|"Accesses"| Website["docs.tooljet.ai"]
    Website -->|"Renders"| DocusaurusCore["Docusaurus Engine"]
    DocusaurusCore -->|"Processes"| MarkdownContent["Markdown/MDX Content"]
    DocusaurusCore -->|"Uses"| SidebarConfig["sidebars.js"]
    DocusaurusCore -->|"Applies"| Styling["Tailwind & custom.css"]
    DocusaurusCore -->|"Implements"| Versioning["docusaurus.config.js Versions"]
    
    Developer(["Documentation Developer"]) -->|"Creates/Edits"| MarkdownContent
    Developer -->|"Configures"| SidebarConfig
    Developer -->|"Manages"| Versioning
```

Sources:
- [docs/docusaurus.config.js:16-25]()
- [docs/sidebars.js:10-12]()
- [docs/package.json:16-21]()

## Documentation System Architecture

The documentation system consists of several key components that work together to create the ToolJet documentation website. It utilizes a versioned structure to support multiple releases simultaneously.

```mermaid
graph TD
    subgraph "Documentation Repository Structure (docs/)"
        DocsRoot["Root Directory"]
        DocsRoot --> ConfigFiles["Configuration Files
        docusaurus.config.js
        sidebars.js
        package.json"]
        DocsRoot --> CurrentDocs["docs/ (Beta Version)"]
        DocsRoot --> VersionedDocs["versioned_docs/
        version-3.0.0-LTS/
        version-2.50.0-LTS/"]
        DocsRoot --> VersionedSidebars["versioned_sidebars/
        version-3.0.0-LTS-sidebars.json
        version-2.50.0-LTS-sidebars.json"]
        DocsRoot --> Static["static/ (Images, Favicon)"]
        DocsRoot --> Src["src/ (CSS, Components)"]
    end
```

Sources:
- [docs/docusaurus.config.js:153-169]()
- [docs/package.json:5-15]()
- [docs/sidebars.js:1-115]()

## Documentation Content Organization

The documentation content is organized into hierarchical sections defined by the sidebar configuration. This structure helps users navigate through different documentation topics.

The main sections of the documentation include:

| Section | Description | Key Path |
| ------- | ----------- | ---- |
| Getting Started | Introduction, platform overview, and quick start guides | `getting-started/` |
| Build with AI | AI-powered application generation and assistant features | `build-with-ai/` |
| App Builder | Core documentation for the UI editor, canvas, and components | `app-builder/` |
| Deployment | Setup guides for Docker, K8s, AWS, and other providers | `setup/` |
| ToolJet Concepts | Core primitives like Queries, Data Sources, and Events | `tooljet-concepts/` |
| Marketplace | Documentation for plugins and extensions | `marketplace/` |

For more details on the specific Docusaurus setup, see [Docusaurus Configuration and Structure](#6.1).

Sources:
- [docs/sidebars.js:12-205]()
- [docs/versioned_sidebars/version-3.0.0-LTS-sidebars.json:2-205]()

## Documentation and Code Relationship

The documentation system is designed to thoroughly document all aspects of the ToolJet platform. This diagram illustrates how documentation components relate to the actual code entities they describe.

```mermaid
graph TD
    subgraph "Documentation Space"
        AppBuilderDocs["app-builder/canvas.md"]
        DataSourcesDocs["tooljet-concepts/what-are-datasources.md"]
        TJDBDocs["tooljet-db/tooljet-database.md"]
        PluginDocs["marketplace/marketplace-overview.md"]
    end
    
    subgraph "Code Entity Space"
        FrontendCanvas["Frontend Canvas Engine"]
        QueryService["Backend QueryService.ts"]
        PostgrestProxy["PostgREST Proxy Service"]
        MarketplaceController["Marketplace Controller"]
    end
    
    AppBuilderDocs -->|"Documents"| FrontendCanvas
    DataSourcesDocs -->|"Explains"| QueryService
    TJDBDocs -->|"Describes"| PostgrestProxy
    PluginDocs -->|"Covers"| MarketplaceController
```

Sources:
- [docs/sidebars.js:134-166]()
- [docs/docs/marketplace/marketplace_overview.md:6-12]()

## Versioning System

ToolJet documentation uses Docusaurus's versioning feature to maintain multiple documentation versions corresponding to different ToolJet releases. The system currently supports a Beta version (current), 3.0.0-LTS, and 2.50.0-LTS.

| Version Label | Path | Configuration Status |
| ------------- | ---- | -------------------- |
| 3.1.0-Beta 🚧 | `/beta` | `current` |
| 3.0.0-LTS | `/` (default) | `lastVersion` |
| 2.50.0-LTS | `/2.50.0-LTS` | `versioned` |

Sources:
- [docs/docusaurus.config.js:153-169]()
- [docs/versioned_docs/version-2.50.0-LTS/homePageData.js:1-30]()

## Content Creation and Formatting

### MDX and Custom Components
The documentation leverages MDX to include interactive React components within Markdown. The home page, for example, uses components like `IconCard` and `SmallCard` defined in the home page MDX to provide a modern landing experience.

```javascript
export const IconCard = ({ icon: Icon, title, content, color, href }) => (
    <Card href={href} className="...">
        {/* Component logic */}
    </Card>
);
```

### Styling
Styling is managed through a combination of Infima (Docusaurus default), Tailwind CSS, and custom overrides in `custom.css`. ToolJet specifically configures primary colors like `--ifm-color-primary: #4d72fa` and integrates custom fonts like `IBM Plex Sans`.

Sources:
- [docs/versioned_docs/version-2.50.0-LTS/doc-home-page.mdx:95-109]()
- [docs/src/css/custom.css:10-52]()
- [docs/package.json:31]()

## Contributing and Development

ToolJet documentation is open to contributions. For a detailed guide on setting up the local environment and contributing, see [Contributing Guide](#6.2).

### Local Development Setup
The `package.json` file defines scripts for managing the documentation site locally:
1. Navigate to the `docs` directory.
2. Install dependencies: `npm install`.
3. Start the server: `npm start`.
4. Build for production: `npm run build`.

Sources:
- [docs/package.json:5-15]()

## Search and Redirects

The documentation includes advanced navigation features:
- **Algolia Search**: Integrated via the `algolia` configuration in `themeConfig` using index `tooljet` and `contextualSearch: true`.
- **Redirects**: The `@docusaurus/plugin-client-redirects` plugin handles legacy URLs to ensure SEO stability and user experience, including mapping the root `/` to `/docs/`.

Sources:
- [docs/docusaurus.config.js:136-142]()
- [docs/docusaurus.config.js:192-205]()

---

