<!-- source: DeepWiki mcp.deepwiki.com · repo puppeteer/puppeteer · page 5 Build System · fetched 2026-11-19 -->

# Build System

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



## Purpose and Scope

This document describes the monorepo build system used by Puppeteer, which orchestrates compilation, task dependencies, and bundling across multiple packages. The build system ensures correct execution order, incremental builds, and multi-format output generation.

This is a parent page. For detailed technical information, refer to the following child pages:
- [Wireit Task Orchestration](#5.1) — Covers Wireit configuration, task dependencies, Herebyfile tasks, and incremental builds.
- [Package Build Pipelines](#5.2) — Covers TypeScript compilation, API extraction, injected-script bundling, ES5 rollup builds, and type generation.

Sources: [package.json:1-214](), [packages/puppeteer-core/package.json:1-167]()

## Build Technologies Overview

Puppeteer's build architecture relies on a combination of workspace orchestration tools and standard compilers to manage a multi-package monorepo:

| Technology | Purpose | Used In |
|------------|---------|---------|
| **Wireit** | Task orchestration and incremental builds | Root and all packages [package.json:44-153](), [packages/puppeteer-core/package.json:47-136]() |
| **TypeScript** | Source compilation (`tsc -b`) | All packages [packages/puppeteer-core/package.json:81](), [packages/puppeteer/package.json:74]() |
| **API Extractor** | Type definition bundling (`api-extractor`) | `puppeteer`, `puppeteer-core` [packages/puppeteer-core/package.json:70,110](), [packages/puppeteer/package.json:64,89]() |
| **Rollup** | ES5 IIFE bundling for browsers | `puppeteer-core` [packages/puppeteer-core/package.json:97-108]() |
| **Hereby** | Build task runner for core tasks | `puppeteer-core` [packages/puppeteer-core/package.json:81-92]() |
| **npm Workspaces** | Monorepo package management | Root [package.json:206-213]() |

Sources: [package.json:1-214](), [packages/puppeteer-core/package.json:1-167]()

## Monorepo Build Orchestration

The root build orchestration relies on Wireit to link package-level scripts and ensure tasks execute in the correct dependency order. Cross-package dependencies (such as `puppeteer` depending on `puppeteer-core` and `@puppeteer/browsers`) are automatically resolved, enabling parallel execution where safe.

```mermaid
graph TB
    ROOT["npm run build"]
    BROWSERS_BUILD["@puppeteer/browsers:build"]
    CORE_BUILD["puppeteer-core:build"]
    PUPPETEER_BUILD["puppeteer:build"]
    TESTSERVER_BUILD["testserver:build"]
    TEST_BUILD["test:build"]
    INSTALL_BUILD["test/installation:build"]
    
    ROOT --> BROWSERS_BUILD
    ROOT --> CORE_BUILD
    ROOT --> PUPPETEER_BUILD
    ROOT --> TESTSERVER_BUILD
    ROOT --> TEST_BUILD
    ROOT --> INSTALL_BUILD
    
    CORE_BUILD --> BROWSERS_BUILD
    PUPPETEER_BUILD --> CORE_BUILD
    PUPPETEER_BUILD --> BROWSERS_BUILD
    TEST_BUILD --> PUPPETEER_BUILD
    TEST_BUILD --> TESTSERVER_BUILD
```

Sources: [package.json:46-64](), [packages/puppeteer/package.json:57-62](), [packages/puppeteer-core/package.json:63-69]()

For details on how Wireit coordinates these task graphs, handles incremental file tracking, and executes `Herebyfile` scripts, see [Wireit Task Orchestration](#5.1).

## Package Build Pipelines

Each package implements its own build pipeline tailored to its output requirements—ranging from simple TypeScript compilation for schematics and test servers to multi-stage pipelines involving API extraction, Rollup bundling, and script injection for `puppeteer-core`.

```mermaid
graph LR
    SRC["src/**/*.ts"] --> TSC["TypeScript Compilation"]
    TSC --> OUT_CJS["CommonJS and ESM Outputs"]
    TSC --> API_EXT["API Extractor"]
    API_EXT --> TYPES["lib/types.d.ts"]
    TYPES --> ROLLUP["Rollup Bundling"]
    ROLLUP --> ES5["ES5 IIFE Browser Bundle"]
```

Sources: [packages/puppeteer-core/package.json:63-123](), [packages/puppeteer/package.json:57-102]()

For details on individual package build pipelines, type generation, API extraction, and script bundling, see [Package Build Pipelines](#5.2).

---

