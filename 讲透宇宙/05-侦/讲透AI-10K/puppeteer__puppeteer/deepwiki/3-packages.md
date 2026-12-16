<!-- source: DeepWiki mcp.deepwiki.com · repo puppeteer/puppeteer · page 3 Packages · fetched 2026-11-19 -->

# Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [tools/docgen/package.json](tools/docgen/package.json)
- [tools/eslint/package.json](tools/eslint/package.json)
- [tools/merge-canary-test-expectations.mjs](tools/merge-canary-test-expectations.mjs)
- [tools/mocha-runner/package.json](tools/mocha-runner/package.json)
- [versions.json](versions.json)

</details>



This page provides an overview of the publishable packages and internal monorepo tooling within the Puppeteer codebase. Puppeteer is organized as a monorepo managed via npm workspaces, separating user-facing automation APIs, browser management utilities, and framework integrations into distinct packages. For deep technical details on specific packages, consult the designated child pages.

Sources: [package.json:206-213]()

## Monorepo Package Architecture

The following diagram illustrates the relationship between the core packages, integration packages, and internal development tools within the monorepo workspaces.

```mermaid
graph TD
    subgraph "Core Packages"
        A["puppeteer"] --> B["puppeteer-core"]
        A --> C["@puppeteer/browsers"]
        B -.-> C
    end
    
    subgraph "Integration Packages"
        D["@puppeteer/ng-schematics"]
    end
    
    subgraph "Internal Tools"
        E["@pptr/testserver"]
        F["@puppeteer/docgen"]
        G["@puppeteer/mocha-runner"]
    end
    
    A --> D
```

Sources: [package.json:197-205](), [packages/puppeteer/package.json:1-145](), [packages/puppeteer-core/package.json:1-167]()

---

## 3.1 puppeteer

The `puppeteer` package is the full-featured, standard distribution designed for most end users. It bundles core automation capabilities with automatic browser downloading, installation scripts, CLI tools, and configuration resolution.

- **Automatic Browser Management:** Automatically installs compatible browser binaries during post-install execution [packages/puppeteer/package.json:42]().
- **CLI and Configuration:** Resolves user configurations via `lilconfig` [packages/puppeteer/package.json:138]() and provides command-line utilities.

For details, see [puppeteer](#3.1).

Sources: [packages/puppeteer/package.json:1-145]()

---

## 3.2 puppeteer-core

The `puppeteer-core` package provides the core Puppeteer API without any browser bundling or automatic downloads. It is lightweight and intended for scenarios where you manage existing browser installations manually or target remote/embedded browser environments.

- **API Surface & Exports:** Defines explicit ESM, CommonJS, and browser entrypoints [packages/puppeteer-core/package.json:12-30]().
- **Protocols:** Integrates directly with `devtools-protocol` and `chromium-bidi` [packages/puppeteer-core/package.json:152-153]().

For details, see [puppeteer-core](#3.2).

Sources: [packages/puppeteer-core/package.json:1-167]()

---

## 3.3 @puppeteer/browsers

The `@puppeteer/browsers` package is a standalone library and CLI utility responsible for browser download, installation, cache management, and launching utilities across Chrome, Chrome for Testing, Chrome Headless Shell, and Firefox.

- **Cache Management:** Manages local storage caches for browser binaries.
- **Launch Utilities:** Provides low-level programmatic launch helpers used across test suites and packages.

For details, see [@puppeteer/browsers](#3.3).

Sources: [packages/puppeteer-core/package.json:151](), [packages/puppeteer/package.json:135]()

---

## 3.4 @puppeteer/ng-schematics

The `@puppeteer/ng-schematics` package provides Angular schematics and custom builders to simplify integrating Puppeteer-based end-to-end testing into Angular CLI workspaces.

- **Integration:** Adds configuration templates, builders, and smoke tests to Angular applications [packages/ng-schematics/package.json:1-73]().

For details, see [@puppeteer/ng-schematics](#3.4).

Sources: [packages/ng-schematics/package.json:1-73]()

---

## 3.5 Browser-side and Extension Targets

Puppeteer supports running `puppeteer-core` inside alternative runtime environments such as web browsers or Chrome extensions.

- **Entrypoints & Transport:** Utilizes specialized entrypoints like `puppeteer-core-browser.js` [packages/puppeteer-core/package.json:13]() and `ExtensionTransport` to communicate with extension background scripts or web APIs.

For details, see [Browser-side and Extension Targets](#3.5).

Sources: [packages/puppeteer-core/package.json:13]()

---

## Internal Development Tools

In addition to publishable packages, the monorepo includes several internal workspace packages dedicated to building, testing, and documentation generation:

| Package | Purpose | Sources |
|---|---|---|
| `@pptr/testserver` | Local HTTP/WebSocket test server used in test suites | [packages/testserver/package.json:1-37]() |
| `@puppeteer/docgen` | API documentation generator leveraging `api-extractor` | [tools/docgen/package.json:1-32]() |
| `@puppeteer-test/installation` | Verifies published package tarballs and installation flows | [test/installation/package.json:1-62]() |

Sources: [package.json:206-213](), [packages/testserver/package.json:1-37](), [tools/docgen/package.json:1-32](), [test/installation/package.json:1-62]()

---

