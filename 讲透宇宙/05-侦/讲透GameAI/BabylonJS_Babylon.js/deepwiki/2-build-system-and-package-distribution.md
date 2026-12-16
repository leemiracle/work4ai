<!-- source: DeepWiki mcp.deepwiki.com · repo BabylonJS/Babylon.js · page 2 Build System and Package Distribution · fetched 2026-11-12 -->

# Build System and Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- package-lock.json
- package.json
- packages/public/@babylonjs/core/package.json
- packages/public/@babylonjs/gui-editor/package.json
- packages/public/@babylonjs/gui/package.json
- packages/public/@babylonjs/inspector/package.json
- packages/public/@babylonjs/loaders/package.json
- packages/public/@babylonjs/materials/package.json
- packages/public/@babylonjs/node-editor/package.json
- packages/public/@babylonjs/post-processes/package.json
- packages/public/@babylonjs/procedural-textures/package.json
- packages/public/@babylonjs/serializers/package.json
- packages/public/@babylonjs/viewer/package.json
- packages/public/umd/babylonjs-gui-editor/package.json
- packages/public/umd/babylonjs-gui/package.json
- packages/public/umd/babylonjs-inspector/package.json
- packages/public/umd/babylonjs-ktx2decoder/package.json
- packages/public/umd/babylonjs-loaders/package.json
- packages/public/umd/babylonjs-materials/package.json
- packages/public/umd/babylonjs-node-editor/package.json
- packages/public/umd/babylonjs-post-process/package.json
- packages/public/umd/babylonjs-procedural-textures/package.json
- packages/public/umd/babylonjs-serializers/package.json
- packages/public/umd/babylonjs/package.json

</details>



This document provides a high-level overview of the Babylon.js build infrastructure and package distribution strategy within the monorepo. It explains how the source code is structured, built, and transformed into various package formats tailored to different usage scenarios. It also outlines the orchestration tools enabling efficient builds and the handling of non-TypeScript assets. For in-depth technical details, please refer to the associated child pages:

- [Monorepo Architecture and Build Scripts](#2.1) — Detailed npm workspace layout, Nx orchestration, build targets, and custom tooling.
- [Package Distribution Formats](#2.2) — Explanation of UMD, ES6, and LTS formats and their package dependencies.
- [Development Workflow and CI/CD](#2.3) — Development server setup, watch mode, hot reload, and CI/CD pipelines.

---

## Overview of the Build System

Babylon.js’s source code resides primarily in the `packages/dev` and `packages/tools` directories within a monorepo managed by npm workspaces and orchestrated with `nx` [.package.json:40-56](). This modular structure enables simultaneous development and building of multiple interdependent packages.

The build system includes compilation of TypeScript sources via `tsc` and preprocessing of non-code assets such as shaders and textures using custom build tooling (`@dev/build-tools`). The output consists of distributed packages in several formats catering to legacy script tag usages as well as modern ES module bundlers.

### Build Tool Entity Mapping

```mermaid
graph TB
    subgraph "Root Workspace [package.json]"
        RootConfig["package.json scripts"]
    end

    subgraph "Orchestration Layer [nx]"
        NxTaskRunner["nx run-many"]
    end

    subgraph "Compilation Tools [@dev/build-tools]"
        BuildTools["build-tools -c build-shaders / pa"]
        TSCompiler["tsc -b tsconfig.devpackages.json"]
    end

    subgraph "Output Packages"
        CoreES6["@babylonjs/core"]
        UMDBundle["babylonjs (UMD)"]
    end

    RootConfig -->|"npm run build:es6"| NxTaskRunner
    NxTaskRunner -->|"build:es6:libs"| BuildTools
    BuildTools --> TSCompiler
    TSCompiler --> CoreES6
    NxTaskRunner -->|"build:umd:libs"| UMDBundle
```
**Sources:** [package.json:40-77](), [packages/public/@babylonjs/core/package.json:17-23]()

---

## 2.1. Monorepo Architecture and Build Scripts

The repository uses npm workspaces to link packages under `packages/` and relies on `nx` for parallel task execution and dependency graph management [.package.json:40-56](). Custom scripts in `package.json` define entry points for building source packages, generating declarations, compiling shaders, and executing tree-shaking audits.

For details, see [Monorepo Architecture and Build Scripts](#2.1).

**Sources:** [package.json:40-102]()

---

## 2.2. Package Distribution Formats

Babylon.js supports multiple package distribution formats built from the same codebase: **UMD** (for script tag / CDN inclusions), **ES6** (modular, tree-shakeable for modern bundlers), and **LTS** (long-term support targets). Packages declare dependencies and peer dependencies carefully to avoid version fragmentation and ensure optimal bundle sizing [.package.json:61-66](), [packages/public/@babylonjs/viewer/package.json:44-56]().

### Package Distribution Pipeline

```mermaid
graph LR
    subgraph "Source Code Space"
        SrcCore["@babylonjs/core src/"]
    end

    subgraph "Build Process"
        Compile["tsc -b tsconfig.build.json"]
        RollupBundle["rollup -c rollup.config.dist.esm.mjs"]
    end

    subgraph "Distribution Output"
        ES6Output["ES6 Modules (index.js)"]
        UMDOutput["UMD Bundles (babylon.js)"]
    end

    SrcCore --> Compile
    Compile --> ES6Output
    Compile --> RollupBundle
    RollupBundle --> UMDOutput
```
**Sources:** [packages/public/@babylonjs/core/package.json:17-23](), [packages/public/@babylonjs/viewer/package.json:36-40]()

For details, see [Package Distribution Formats](#2.2).

---

## 2.3. Development Workflow and CI/CD

Local development leverages watch modes (`watch:dev`, `watch:shaders`, `watch:assets`) to provide fast feedback loops [.package.json:67-77](). Integration with Azure Pipelines and GitHub workflows handles automated testing, visualization regression suites via Playwright, and package publishing.

For details, see [Development Workflow and CI/CD](#2.3).

**Sources:** [package.json:67-96]()

---

