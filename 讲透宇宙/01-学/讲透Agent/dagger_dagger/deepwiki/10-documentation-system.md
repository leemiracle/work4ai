<!-- source: DeepWiki mcp.deepwiki.com · repo dagger/dagger · page 10 Documentation System · fetched 2026-11-13 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.gitignore](docs/.gitignore)
- [docs/_README.md](docs/_README.md)
- [docs/current_docs/getting-started/cloud-checks.mdx](docs/current_docs/getting-started/cloud-checks.mdx)
- [docs/current_docs/getting-started/install.mdx](docs/current_docs/getting-started/install.mdx)
- [docs/current_docs/getting-started/introduction.mdx](docs/current_docs/getting-started/introduction.mdx)
- [docs/current_docs/getting-started/quickstart.mdx](docs/current_docs/getting-started/quickstart.mdx)
- [docs/current_docs/getting-started/try-dagger.mdx](docs/current_docs/getting-started/try-dagger.mdx)
- [docs/docusaurus.config.ts](docs/docusaurus.config.ts)
- [docs/package.json](docs/package.json)
- [docs/plugins/llms-txt-plugin/index.ts](docs/plugins/llms-txt-plugin/index.ts)
- [docs/plugins/local-search/index.js](docs/plugins/local-search/index.js)
- [docs/src/components/Recording.tsx](docs/src/components/Recording.tsx)
- [docs/src/css/custom.scss](docs/src/css/custom.scss)
- [docs/static/img/cloud-trace.gif](docs/static/img/cloud-trace.gif)
- [docs/static/img/dagger-factory-share.jpg](docs/static/img/dagger-factory-share.jpg)
- [docs/static/img/daggernaut-carpenter-robots-share.jpg](docs/static/img/daggernaut-carpenter-robots-share.jpg)
- [docs/static/img/readme/cloud-trace.gif](docs/static/img/readme/cloud-trace.gif)
- [docs/static/img/readme/da-robots-white-box.svg](docs/static/img/readme/da-robots-white-box.svg)
- [docs/static/img/readme/dagger-factory.jpg](docs/static/img/readme/dagger-factory.jpg)
- [docs/static/img/x-icon.svg](docs/static/img/x-icon.svg)
- [docs/static/recordings/init.cast](docs/static/recordings/init.cast)
- [docs/static/recordings/select-compute-use.cast](docs/static/recordings/select-compute-use.cast)
- [docs/yarn.lock](docs/yarn.lock)

</details>



## Purpose and Scope

The Dagger documentation system provides a comprehensive, high-performance web interface and agent-readable artifacts for Dagger users and contributors. Built on Docusaurus 3.9.2 [docs/package.json:21-22](), the documentation infrastructure manages versioned content [docs/_README.md:11-15](), client-side search indexing [docs/plugins/local-search/index.js:40-46](), LLM content aggregation [docs/plugins/llms-txt-plugin/index.ts:18-24](), and custom API reference generation [docs/docusaurus.config.ts:186-188](). 

This is a parent page providing a high-level overview of the documentation stack. For detailed technical information, see the child pages:
- [Documentation Architecture](#10.1)
- [Documentation Build Pipeline](#10.2)

---

## System Architecture & Code Mapping

The Docusaurus configuration file [docs/docusaurus.config.ts:1-204]() acts as the control plane that binds core presets, third-party libraries, and custom plugins together into a unified build pipeline.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CoreConfig["Core Docusaurus Configuration"]
        SearchSystem["Client-Side Search Indexing"]
        LLMExport["AI-Friendly Text Export"]
        APIReference["GraphQL API Reference"]
    end

    subgraph "CodeEntitySpace"
        ConfigTS["docs/docusaurus.config.ts"]
        LocalSearchJS["docs/plugins/local-search/index.js"]
        LLMsPluginTS["docs/plugins/llms-txt-plugin/index.ts"]
        ApiRefPlugin["docs/plugins/dagger-api-reference"]
    end

    CoreConfig --> ConfigTS
    SearchSystem --> LocalSearchJS
    LLMExport --> LLMsPluginTS
    APIReference --> ApiRefPlugin
```
Sources: [docs/docusaurus.config.ts:1-204](), [docs/plugins/local-search/index.js:40-46](), [docs/plugins/llms-txt-plugin/index.ts:18-24]()

---

## Content Organization and Versioning

Content is organized within the `/docs` directory structure, separating unreleased changes from stable snapshot releases [docs/_README.md:5-16](). 

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NextDocs["Unreleased Next Docs"]
        StableDocs["Stable Release Docs"]
        VersionOrder["Version Ordering"]
    end

    subgraph "CodeEntitySpace"
        CurrentDocsDir["docs/current_docs/"]
        VersionedDocsDir["docs/versioned_docs/"]
        VersionsJson["docs/versions.json"]
    end

    NextDocs --> CurrentDocsDir
    StableDocs --> VersionedDocsDir
    VersionOrder --> VersionsJson
```
Sources: [docs/_README.md:11-14](), [docs/docusaurus.config.ts:10-15]()

For information on how sidebars and Markdown processing are structured, refer to [Documentation Architecture](#10.1).

---

## Build Pipeline and Special Features

The documentation build integrates performance boosters such as SWC and Rspack via Docusaurus's experimental faster features [docs/docusaurus.config.ts:80-90]() alongside specialized generators.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        MarkdownFiles["Markdown Sources"]
        BuildEngine["Fast Bundler Engine"]
        StaticSite["Static HTML & Assets"]
    end

    subgraph "CodeEntitySpace"
        MDXSource["docs/current_docs/**/*.mdx"]
        FasterConfig["docs/docusaurus.config.ts (experimental_faster)"]
        DistOutput["docs/build/"]
    end

    MDXSource --> FasterConfig
    FasterConfig --> DistOutput
```
Sources: [docs/docusaurus.config.ts:80-90](), [docs/package.json:5-12]()

For details on schema generation, Sass compilation, and Netlify deployment pipelines, see [Documentation Build Pipeline](#10.2).

---

