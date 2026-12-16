<!-- source: DeepWiki mcp.deepwiki.com · repo puppeteer/puppeteer · page 8 Documentation System · fetched 2026-11-19 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/puppeteer.browser.wsendpoint.md](docs/api/puppeteer.browser.wsendpoint.md)
- [docs/contributing.md](docs/contributing.md)
- [tools/docgen/src/custom_markdown_documenter.ts](tools/docgen/src/custom_markdown_documenter.ts)
- [tools/docgen/src/docgen.ts](tools/docgen/src/docgen.ts)
- [tools/merge-changelogs.ts](tools/merge-changelogs.ts)
- [website/docusaurus.config.js](website/docusaurus.config.js)
- [website/materialize-docs.ts](website/materialize-docs.ts)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/src/theme/SearchBar/index.js](website/src/theme/SearchBar/index.js)
- [website/src/theme/SearchBar/styles.css](website/src/theme/SearchBar/styles.css)
- [website/src/theme/SearchMetadata/index.js](website/src/theme/SearchMetadata/index.js)
- [website/src/theme/SearchPage/index.js](website/src/theme/SearchPage/index.js)

</details>



## Purpose and Scope

This page provides a high-level overview of the Puppeteer documentation system, which encompasses documentation generation, website architecture, version management, and publishing to [pptr.dev](https://pptr.dev). The documentation pipeline combines manually authored guides with automated API reference extraction from source code TSDoc comments.

This is a PARENT page. For comprehensive technical details, refer to the following child pages:
- [Docusaurus Website](#8.1) — Covers Docusaurus configuration, Algolia search theme components, materialization scripts, version management, and deployment.
- [API Documentation Generation](#8.2) — Covers API Extractor, the `docgen` tool, generated markdown docs, JSDoc examples, and validation workflows.

Sources: [website/package.json:1-53](), [docs/contributing.md:193-200]()

---

## Overview of the Documentation Architecture

The Puppeteer documentation system bridges human-authored markdown guides and machine-readable TSDoc comments into a unified static website. The architecture relies on Docusaurus as the static site generator, alongside custom tooling like `tools/docgen` and `website/materialize-docs.ts` to orchestrate multi-version releases and API extraction.

Title: DocSystemOverview
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Guides[""ManualGuidesAndTutorials""]
        APIComments[""TSDocSourceComments""]
        SearchUI[""AlgoliaDocSearchUI""]
    end

    subgraph "CodeEntitySpace"
        Config[""website/docusaurus.config.js""]
        Materialize[""website/materialize-docs.ts""]
        Docgen[""tools/docgen/src/docgen.ts""]
        SearchTheme[""website/src/theme/SearchBar/index.js""]
    end

    Guides --> Config
    APIComments --> Docgen
    SearchUI --> SearchTheme
    Config --> Materialize
```

Sources: [website/docusaurus.config.js:77-117](), [website/materialize-docs.ts:203-245](), [tools/docgen/src/docgen.ts:11-22](), [website/src/theme/SearchBar/index.js:55-73]()

---

## 8.1 Docusaurus Website

The website frontend is built using Docusaurus 3, configured in `website/docusaurus.config.js`. It includes custom theme components for Algolia search integration, version-aware facet filters, and automated release materialization scripts that pull documentation and changelogs from tagged releases.

For details, see [Docusaurus Website](#8.1).

Sources: [website/package.json:1-35](), [website/docusaurus.config.js:77-160](), [website/materialize-docs.ts:1-50]()

---

## 8.2 API Documentation Generation

Puppeteer's API documentation is automatically generated from TypeScript source code. Using `@microsoft/api-extractor` and a custom markdown documenter located in `tools/docgen`, TSDoc annotations (such as `@public`, `@internal`, and `@example`) are parsed into structured markdown files under `docs/api/` and `docs/browsers-api/`.

For details, see [API Documentation Generation](#8.2).

Sources: [docs/contributing.md:193-221](), [tools/docgen/src/docgen.ts:11-22](), [tools/docgen/src/custom_markdown_documenter.ts:88-109]()

---

## Documentation Pipeline Summary

The build and generation workflow coordinates wireit tasks, documentation generators, and Docusaurus compilation steps to produce the final site assets.

Title: DocBuildPipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawTSDoc[""SourceCodeTSDocComments""]
        ManualMarkdown[""MarkdownFilesInDocsDir""]
    end

    subgraph "CodeEntitySpace"
        Extractor[""packages/puppeteer-core""]
        GenScript[""tools/docgen/src/docgen.ts""]
        ConfigScript[""website/docusaurus.config.js""]
        BuildOutput[""website/build""]
    end

    RawTSDoc --> Extractor
    Extractor --> GenScript
    ManualMarkdown --> ConfigScript
    GenScript --> ConfigScript
    ConfigScript --> BuildOutput
```

Sources: [website/package.json:5-16](), [tools/docgen/src/docgen.ts:11-22](), [website/docusaurus.config.js:77-117]()

---

