<!-- source: DeepWiki mcp.deepwiki.com · repo apache/superset · page 6 Documentation System · fetched 2026-11-19 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.rat-excludes](.rat-excludes)
- [README.md](README.md)
- [docs/.gitignore](docs/.gitignore)
- [docs/docusaurus.config.ts](docs/docusaurus.config.ts)
- [docs/package.json](docs/package.json)
- [docs/src/pages/inTheWild.tsx](docs/src/pages/inTheWild.tsx)
- [docs/src/pages/index.tsx](docs/src/pages/index.tsx)
- [docs/src/resources/data.js](docs/src/resources/data.js)
- [docs/src/styles/custom.css](docs/src/styles/custom.css)
- [docs/src/theme.d.ts](docs/src/theme.d.ts)
- [docs/src/types/yaml.d.ts](docs/src/types/yaml.d.ts)
- [docs/src/webpack.extend.ts](docs/src/webpack.extend.ts)
- [docs/static/img/databases/ibm-db2.svg](docs/static/img/databases/ibm-db2.svg)
- [docs/static/img/databases/mariadb.png](docs/static/img/databases/mariadb.png)
- [docs/static/img/databases/mysql.png](docs/static/img/databases/mysql.png)
- [docs/static/img/databases/tdengine.png](docs/static/img/databases/tdengine.png)
- [docs/static/llms.txt](docs/static/llms.txt)
- [docs/tsconfig.json](docs/tsconfig.json)
- [docs/yarn.lock](docs/yarn.lock)
- [superset-embedded-sdk/.npmrc](superset-embedded-sdk/.npmrc)
- [superset-frontend/.npmrc](superset-frontend/.npmrc)
- [superset-websocket/.npmrc](superset-websocket/.npmrc)

</details>



## Purpose and Scope

The documentation system for Apache Superset is powered by a Docusaurus 3-based static site generator configured in `docs/docusaurus.config.ts` [docs/docusaurus.config.ts:1-20](). It provides a robust, multi-track publishing pipeline that manages user guides, administrator instructions, developer tutorials, and component libraries. 

As a parent overview page, this document outlines the high-level architecture of the site infrastructure and its content processing pipeline. For deep technical details on custom Webpack extensions, theme components, and doc generation scripts, refer to [Docusaurus Site Infrastructure](#6.1). For details on the independently-versioned documentation tracks and their directory structures, refer to [Documentation Content and Versioning](#6.2).

Sources: [docs/docusaurus.config.ts:1-20](), [docs/package.json:1-45]()

---

## Site Infrastructure and Build Pipeline

The documentation infrastructure combines Docusaurus core plugins (`@docusaurus/preset-classic`, `docusaurus-plugin-openapi-docs`, and `@docusaurus/theme-mermaid`) with custom Webpack extensions defined in `docs/src/webpack.extend.ts` [docs/package.json:45-85](), [docs/src/webpack.extend.ts:24-30](). The build system leverages SWC (`swc-loader`) to transpile React components from `superset-frontend` efficiently, while shimming heavy dependencies to prevent out-of-memory errors during static generation [docs/src/webpack.extend.ts:70-140]().

The build workflow coordinates several generation scripts defined in `docs/package.json` to assemble OpenAPI specs, database engine metadata, and component documentation before invoking the Docusaurus compiler [docs/package.json:6-44]().

Title: Docusaurus Content Pipeline and Build Flow
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Documentation Source & Metadata"]
        Readme["README.md"]
        OpenApi["openapi.json"]
        DbMetadata["databases.json"]
        VersionsCfg["versions-config.json"]
    end

    subgraph CodeEntitySpace["Code Generation Scripts"]
        InitScript["_init (package.json)"]
        FixOpenApi["scripts/fix-openapi-spec.py"]
        GenDbDocs["scripts/generate-database-docs.mjs"]
        DocusaurusConfig["docs/docusaurus.config.ts"]
    end

    subgraph OutputSpace["Docusaurus Build Artifacts"]
        IntroMd["docs/intro.md"]
        ApiDocs["developer-docs/api/"]
        DbDocs["docs/databases/"]
        BuiltSite["build/"]
    end

    Readme --> InitScript --> IntroMd
    OpenApi --> FixOpenApi --> ApiDocs
    DbMetadata --> GenDbDocs --> DbDocs
    VersionsCfg --> DocusaurusConfig --> BuiltSite
    IntroMd --> BuiltSite
    ApiDocs --> BuiltSite
    DbDocs --> BuiltSite
```
Sources: [docs/package.json:6-44](), [docs/docusaurus.config.ts:32-178](), [docs/src/webpack.extend.ts:24-100]()

For complete documentation regarding custom Webpack configurations, theme swizzling, redirect rules, and asset generation scripts, see [Docusaurus Site Infrastructure](#6.1).

Sources: [docs/package.json:6-44](), [docs/docusaurus.config.ts:32-178](), [docs/src/webpack.extend.ts:24-100]()

---

## Content Organization and Versioning

Superset maintains four distinct, independently-versioned documentation sections to cater to different user personas: user guides (`user-docs`), administrator guides (`admin-docs`), developer documentation (`developer-docs`), and interactive component examples (`components`) [docs/docusaurus.config.ts:44-178](). 

Each section is mapped to its own version configuration and sidebar path via centralized version metadata (`versions-config.json`) and managed through CLI automation utilities in `docs/scripts/manage-versions.mjs` [docs/package.json:34-43](), [docs/docusaurus.config.ts:32-35]().

Title: Multi-Track Documentation Versioning Architecture
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Documentation Tracks"]
        UserTrack["user_docs (docs/)"]
        AdminTrack["admin_docs (admin_docs/)"]
        DevTrack["developer_docs (developer_docs/)"]
        CompTrack["components (components/)"]
    end

    subgraph CodeEntitySpace["Versioning & Navigation Code"]
        VersionConfig["versions-config.json"]
        ManageVersions["scripts/manage-versions.mjs"]
        SidebarUser["sidebars.js"]
        SidebarAdmin["sidebarAdminDocs.js"]
        SidebarDev["sidebarTutorials.js"]
        SidebarComp["sidebarComponents.js"]
    end

    VersionConfig --> UserTrack
    VersionConfig --> AdminTrack
    VersionConfig --> DevTrack
    VersionConfig --> CompTrack
    ManageVersions --> VersionConfig
    UserTrack --> SidebarUser
    AdminTrack --> SidebarAdmin
    DevTrack --> SidebarDev
    CompTrack --> SidebarComp
```
Sources: [docs/docusaurus.config.ts:44-178](), [docs/package.json:34-43]()

For detailed instructions on structuring markdown files, configuring sidebars, managing version snapshots, and writing custom MDX extensions, see [Documentation Content and Versioning](#6.2).

Sources: [docs/docusaurus.config.ts:44-178](), [docs/package.json:34-43]()

---

