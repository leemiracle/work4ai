<!-- source: DeepWiki mcp.deepwiki.com · repo puppeteer/puppeteer · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Herebyfile.mjs](Herebyfile.mjs)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/ng-schematics/package.json](packages/ng-schematics/package.json)
- [packages/puppeteer-core/package.json](packages/puppeteer-core/package.json)
- [packages/puppeteer-core/src/revisions.ts](packages/puppeteer-core/src/revisions.ts)
- [packages/puppeteer/package.json](packages/puppeteer/package.json)
- [packages/testserver/package.json](packages/testserver/package.json)
- [test/CanaryTestExpectations.json](test/CanaryTestExpectations.json)
- [test/TestExpectations.json](test/TestExpectations.json)
- [test/installation/package.json](test/installation/package.json)
- [test/package.json](test/package.json)
- [tools/build_daily_comment.mjs](tools/build_daily_comment.mjs)
- [tools/docgen/package.json](tools/docgen/package.json)
- [tools/download_chrome_canary.mjs](tools/download_chrome_canary.mjs)
- [tools/eslint/package.json](tools/eslint/package.json)
- [tools/get_deprecated_version_range.mjs](tools/get_deprecated_version_range.mjs)
- [tools/merge-canary-test-expectations.mjs](tools/merge-canary-test-expectations.mjs)
- [tools/mocha-runner/package.json](tools/mocha-runner/package.json)
- [tools/update_browser_revision.mjs](tools/update_browser_revision.mjs)
- [versions.json](versions.json)

</details>



This document provides a high-level introduction to the Puppeteer project, its purpose, architecture, and core components. Puppeteer is a JavaScript library that provides a high-level API to control Chrome or Firefox over the [DevTools Protocol](https://chromedevtools.github.io/devtools-protocol/) or [WebDriver BiDi](https://pptr.dev/webdriver-bidi) [README.md:8-10](). 

For detailed information about core terminology and abstractions (`Browser`, `Page`, `Frame`, `Target`, `ExecutionContext`), see [Key Concepts](#1.1). For details on the monorepo layout, package organization, workspace dependencies, and root-level configuration files, see [Repository Structure](#1.2).

## High-Level Architecture and Purpose

Puppeteer abstracts low-level automation protocols into intuitive JavaScript classes. By default, it runs browsers in headless mode [README.md:11](), but it can also be configured for headful operation. 

The repository is structured as a monorepo containing publishable libraries (`puppeteer`, `puppeteer-core`, `@puppeteer/browsers`, `@puppeteer/ng-schematics`) as well as internal tooling and tests [package.json:206-213]().

### Monorepo Layout and Code Entities

Title: Monorepo Workspace and Package Entities
```mermaid
graph TD
    Root["RootWorkspace<br/>package.json"] --> PuppeteerPkg["PuppeteerPackage<br/>packages/puppeteer"]
    Root --> CorePkg["PuppeteerCorePackage<br/>packages/puppeteer-core"]
    Root --> BrowsersPkg["BrowsersPackage<br/>packages/browsers"]
    Root --> SchematicsPkg["NgSchematicsPackage<br/>packages/ng-schematics"]
    Root --> TestServer["TestServer<br/>packages/testserver"]
    
    PuppeteerPkg -.-> CorePkg
    PuppeteerPkg -.-> BrowsersPkg
    CorePkg -.-> BrowsersPkg
```
Sources: [package.json:206-213](), [packages/puppeteer/package.json:139-141](), [packages/puppeteer-core/package.json:151-151]()

## Key Features and Protocols

Puppeteer supports dual protocol execution across multiple browser engines:
- **Chrome DevTools Protocol (CDP)**: Used for deep Chromium-specific automation and debugging.
- **WebDriver BiDi**: Used for cross-browser support, including Firefox and modern Chrome engines.

### Protocol and Browser Management Mapping

Title: Protocol and Browser Management Code Entities
```mermaid
graph TB
    subgraph "Core Modules"
    Revisions["RevisionsConfig<br/>packages/puppeteer-core/src/revisions.ts"]
    Versions["VersionHistory<br/>versions.json"]
    Config["RootPackageConfig<br/>package.json"]
    end

    subgraph "Execution Protocols"
    CDPImpl["CDP Protocol Handler<br/>packages/puppeteer-core"]
    BiDiImpl["WebDriver BiDi Handler<br/>packages/puppeteer-core"]
    end

    Versions --> Revisions
    Config --> CDPImpl
    Config --> BiDiImpl
    Revisions --> CDPImpl
    Revisions --> BiDiImpl
```
Sources: [packages/puppeteer-core/src/revisions.ts:10-14](), [versions.json:1-10](), [package.json:43-146]()

---

