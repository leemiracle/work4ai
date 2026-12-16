<!-- source: DeepWiki mcp.deepwiki.com · repo langflow-ai/langflow · page 9 Documentation · fetched 2026-11-19 -->

# Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/README.md](docs/README.md)
- [docs/css/code.css](docs/css/code.css)
- [docs/css/components.css](docs/css/components.css)
- [docs/css/custom.css](docs/css/custom.css)
- [docs/css/layout.css](docs/css/layout.css)
- [docs/css/navbar.css](docs/css/navbar.css)
- [docs/css/redocusaurus.css](docs/css/redocusaurus.css)
- [docs/css/sidebar.css](docs/css/sidebar.css)
- [docs/css/tokens.css](docs/css/tokens.css)
- [docs/css/typography.css](docs/css/typography.css)
- [docs/docs/API-Reference/api-openai-responses.mdx](docs/docs/API-Reference/api-openai-responses.mdx)
- [docs/docs/Components/concepts-components.mdx](docs/docs/Components/concepts-components.mdx)
- [docs/docusaurus.config.js](docs/docusaurus.config.js)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [docs/src/theme/Footer.js](docs/src/theme/Footer.js)
- [docs/static/img/langflow-icon-black-transparent.svg](docs/static/img/langflow-icon-black-transparent.svg)
- [docs/static/logos/mcp-icon.svg](docs/static/logos/mcp-icon.svg)
- [src/backend/tests/integration/utils.py](src/backend/tests/integration/utils.py)
- [src/frontend/tests/extended/regression/general-bugs-upload-during-cold-flow-list.spec.ts](src/frontend/tests/extended/regression/general-bugs-upload-during-cold-flow-list.spec.ts)
- [src/frontend/tests/utils/playground/publish-and-open-shareable.ts](src/frontend/tests/utils/playground/publish-and-open-shareable.ts)
- [src/lfx/README.md](src/lfx/README.md)

</details>





## Purpose and Scope

This parent page summarizes Langflow’s Docusaurus documentation site, its content and versioning model, and the relationship between local builds, deployment, and analytics settings. It links to child pages for implementation details. 

Sources: [docs/README.md:1-25](), [docs/docusaurus.config.js:14-35]()

---

## Overview

The documentation site is built with Docusaurus 3 and generates static content into a `build` directory. Its configuration serves documentation at the site root, sets `docs.langflow.org` as the site URL, and defines the active and released documentation versions. 

The site also includes an OpenAPI reference through `redocusaurus`, custom CSS, and a Google Analytics `gtag` configuration. In production, the configuration adds consent defaults and a TrustArc listener that updates Google consent settings. Deployment details and preview workflows are covered by the child pages. 

| Concern | High-level implementation |
|---|---|
| Site configuration and routes | `docs/docusaurus.config.js` |
| Documentation navigation | `sidebars.js`, configured through `sidebarPath` |
| Local development and static build | Scripts in `docs/package.json` |
| Versioned docs | Docusaurus `lastVersion` and `versions` configuration |
| API reference | `redocusaurus` preset configuration |
| Analytics and consent | `gtag` configuration and production `headTags` |

Sources: [docs/docusaurus.config.js:106-180](), [docs/package.json:6-13]()

---

## Docusaurus Configuration and Workspace Setup

`docs/docusaurus.config.js` is the main configuration entry point. It sets site metadata and routing, connects the sidebar configuration, declares versioned documentation, and configures Docusaurus presets and plugins. The package scripts in `docs/package.json` provide the local start, build, serve, deploy, and version commands. 

Title: Documentation configuration mapped to code entities

```mermaid
graph TB
    subgraph "Natural Language Space"
        SiteMetadata["Site metadata and routing"]
        Navigation["Documentation navigation"]
        Versioning["Versioned documentation"]
        BuildCommands["Local and deployment commands"]
        ApiReference["OpenAPI reference"]
    end

    subgraph "Code Entity Space"
        Config["docs/docusaurus.config.js"]
        SidebarConfig["sidebars.js via sidebarPath"]
        PackageScripts["docs/package.json scripts"]
        RedocPlugin["redocusaurus preset"]
        RehypePlugin["rehypeWbrUnderscore"]
    end

    SiteMetadata -->|"title url baseUrl"| Config
    Navigation -->|"sidebarPath"| SidebarConfig
    Versioning -->|"lastVersion versions"| Config
    BuildCommands -->|"start build serve deploy docs:version"| PackageScripts
    ApiReference -->|"openapi spec and route"| RedocPlugin
    Config -->|"rehypePlugins"| RehypePlugin
```

Sources: [docs/docusaurus.config.js:7-10, 14-35, 106-180](), [docs/package.json:6-13]()

For details about Docusaurus configuration, sidebars, versioned docs, plugins, and the build process, see [Documentation Build System](#9.1).

Sources: [docs/docusaurus.config.js:106-180](), [docs/package.json:6-13]()

---

## Build System

The documentation package defines scripts for local development (`start`), static generation (`build`), local serving (`serve`), deployment (`deploy`), and creating a documentation version (`docs:version`). The package declares Docusaurus 3.10.2 and pins Node.js 22.22.0 through Volta. 

The project README describes the build output as static content in `build` and notes that it can be served by a static hosting service. It also documents the release-versioning workflow at a high level: snapshot the docs, update version configuration, build and serve locally, then submit the release changes. 

For details about configuration, content organization, and build behavior, see [Documentation Build System](#9.1).

Sources: [docs/package.json:6-13, 14-39, 53-55](), [docs/README.md:19-25, 40-78]()

---

## Deployment Pipelines and Analytics

The package exposes a Docusaurus `deploy` script, and the README documents using it to publish to the `gh-pages` branch when GitHub Pages is the hosting target. The configuration sets `docs.langflow.org` as the site URL and allows `BASE_URL` to override the base path. 

The configuration includes Google `gtag` tracking and production-only consent handling that starts with analytics and advertising consent denied, then updates Google consent from TrustArc categories and consent-change events. 

Title: Documentation deployment and consent code mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        StaticBuild["Generate static documentation"]
        Publish["Publish documentation"]
        BasePath["Configure deployed base path"]
        ConsentDefaults["Set production consent defaults"]
        ConsentUpdates["Apply consent changes"]
        Tracking["Configure Google tracking"]
    end

    subgraph "Code Entity Space"
        BuildScript["docs/package.json build"]
        DeployScript["docs/package.json deploy"]
        BaseUrl["docusaurus.config.js baseUrl"]
        ProductionCheck["docusaurus.config.js isProduction"]
        ConsentListener["docusaurus.config.js updateGoogleConsent"]
        ConsentEvents["cm_data_subject_consent_changed cm_consent_preferences_set"]
        Gtag["docusaurus.config.js gtag trackingID"]
    end

    StaticBuild -->|"runs"| BuildScript
    Publish -->|"runs"| DeployScript
    BasePath -->|"reads BASE_URL"| BaseUrl
    ConsentDefaults -->|"production headTags"| ProductionCheck
    ConsentUpdates -->|"TrustArc consent mapping"| ConsentListener
    ConsentListener -->|"listens for"| ConsentEvents
    Tracking -->|"G-SLQFLQ3KPT"| Gtag
```

Sources: [docs/package.json:6-13](), [docs/docusaurus.config.js:19-25, 44-103, 153-155]()

For deployment procedures and preview environments, see [Documentation Deployment](#9.2). For analytics events and consent behavior, see [Analytics and Tracking](#9.3).

Sources: [docs/package.json:6-13](), [docs/README.md:91-105](), [docs/docusaurus.config.js:44-103, 153-155]()

---

## Child Pages

- [Documentation Build System](#9.1) — Docusaurus configuration, sidebars, versioned docs, plugins, and build process.
- [Documentation Deployment](#9.2) — GitHub Pages deployment and draft preview system on AWS S3/CloudFront.
- [Analytics and Tracking](#9.3) — IBM Segment integration, event tracking, and consent management.

Sources: [docs/docusaurus.config.js:106-180](), [docs/package.json:6-13](), [docs/README.md:91-105]()

---

