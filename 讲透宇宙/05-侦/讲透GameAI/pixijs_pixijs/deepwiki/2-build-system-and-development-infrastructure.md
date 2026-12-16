<!-- source: DeepWiki mcp.deepwiki.com · repo pixijs/pixijs · page 2 Build System and Development Infrastructure · fetched 2026-11-12 -->

# Build System and Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .configs/knip.jsonc
- .github/actions/setup/action.yml
- .github/actions/unit/action.yml
- .github/workflows/publish-branch.yaml
- .github/workflows/publish-switch.yml
- .github/workflows/pull-name.yml
- .github/workflows/pull-unit.yml
- .github/workflows/pull-visuals.yml
- .github/workflows/push.yml
- .github/workflows/release.yml
- .github/workflows/stack-blitz-publish.yaml
- .gitignore
- .nvmrc
- package-lock.json
- package.json
- scripts/index/index.mts
- scripts/release.mts
- scripts/types/fixTypes.mts
- scripts/utils/exports.mts
- src/assets/__tests__/unresolved.test.ts
- tsconfig.json

</details>



This document provides a comprehensive overview of PixiJS's build system and development infrastructure. It covers the complete workflow from source code compilation to testing, bundling, and release preparation. The system is designed to support a modular TypeScript codebase with multiple output formats, comprehensive testing, and automated quality assurance.

For detailed build configuration and bundling processes, see [Build Configuration](#2.1). For information about the visual testing framework, see [Visual Testing Framework](#2.2). For the overall architecture that this build system supports, see [Architecture Overview](#3).

## Build System Architecture

The PixiJS build system is built around multiple coordinated tools that handle compilation, bundling, testing, and quality assurance. The system supports both library builds and application bundles with different output formats.

Title: Build System Data Flow
```mermaid
flowchart TD
    subgraph "Source Code"
        SRC["src/ TypeScript Sources"]
        TESTS["tests/ Test Suites"]
        SCRIPTS["scripts/ Build Scripts"]
    end

    subgraph "Build Configuration"
        PKG["package.json scripts"]
        TS["tsconfig.json"]
        ROLLUP["rollup.config.js"]
        JEST["jest.config.js"]
    end

    subgraph "Build Pipeline"
        TSC["TypeScript Compilation"]
        BUILD_MTS["scripts/build.mts"]
        ROLLUPBUILD["Rollup Bundling"]
        DTSBUNDLE["dts-bundle-generator"]
    end

    subgraph "Output Artifacts"
        LIB["lib/ (CJS/ESM Modules)"]
        DIST["dist/ (Bundled Files)"]
        TYPES["lib/index.d.ts"]
        DOCS[".s3_uploads/docs/"]
    end

    subgraph "Quality Assurance"
        UNITTEST["jest unit"]
        VISUALTEST["jest visual"]
        LINT["eslint"]
        TYPECHECK["test:types"]
    end

    SRC --> TSC
    SCRIPTS --> BUILD_MTS
    
    PKG --> BUILD_MTS
    PKG --> ROLLUPBUILD
    PKG --> DTSBUNDLE
    
    TS --> TSC
    ROLLUP --> ROLLUPBUILD
    
    TSC --> LIB
    BUILD_MTS --> LIB
    BUILD_MTS --> DIST
    DTSBUNDLE --> TYPES
    
    TESTS --> UNITTEST
    TESTS --> VISUALTEST
    SRC --> LINT
    SRC --> TYPECHECK
```

**Build Pipeline Overview**
The build system coordinates multiple tools through npm scripts defined in `package.json`. The main build command `npm run build` executes `node ./scripts/build.mts` [package.json:40](), which handles the orchestration of Rollup for bundling and TypeScript for individual module compilation. The project uses a workspace-like structure for its `examples` and `playground` [package.json:16-19]().

Sources: [package.json:16-47](), [tsconfig.json:1-34]()

## Development Workflow

The development workflow supports both active development and continuous integration through watch modes, testing, and automated quality checks.

Title: Local Development Infrastructure
```mermaid
flowchart LR
    subgraph "Development Commands"
        START["npm start"]
        WATCHLIB["npm run watch:lib"]
        TESTVIS["npm run test:visual"]
    end

    subgraph "Watch System"
        NODEMON["nodemon"]
        BUILD_DEV["build.mts --dev"]
        PLAYGROUND["playground/"]
    end

    subgraph "Development Server"
        HTTPSERVER["http-server"]
        VIS_ASSETS["tests/visual/assets/"]
    end

    START --> NODEMON
    START --> PLAYGROUND
    WATCHLIB --> NODEMON
    NODEMON --> BUILD_DEV
    
    TESTVIS --> HTTPSERVER
    HTTPSERVER --> VIS_ASSETS
```

**Development Environment Setup**
The development environment uses `nodemon` to watch for file changes in the `src/` directory [package.json:45-46](). The `npm start` command simultaneously launches the development playground and the library watcher [package.json:38](). For visual testing, a local `http-server` is used to serve assets required for scene rendering.

Sources: [package.json:38-47]()

## Testing Infrastructure

PixiJS employs a comprehensive testing strategy that includes unit testing, visual regression testing, and type checking across multiple renderer backends.

Title: Visual Testing Logic (Natural Language to Code)
```mermaid
flowchart TD
    subgraph "Test Definition"
        SCENE_FILE["*.scene.ts"]
        TEST_SCENE["TestScene Interface"]
    end

    subgraph "Execution Engine"
        VISUAL_TEST_TS["tests/visual/visuals.test.ts"]
        RENDER_TEST["renderTest() function"]
        AUTO_DETECT["autoDetectRenderer()"]
    end

    subgraph "Validation"
        PIXELMATCH["pixelmatch"]
        SNAPSHOTS["tests/visual/snapshots/*.png"]
        PR_UPLOADS[".pr_uploads/visual/"]
    end

    SCENE_FILE -- "implements" --> TEST_SCENE
    VISUAL_TEST_TS -- "iterates" --> SCENE_FILE
    VISUAL_TEST_TS -- "calls" --> RENDER_TEST
    RENDER_TEST -- "configures" --> AUTO_DETECT
    RENDER_TEST -- "compares with" --> PIXELMATCH
    PIXELMATCH -- "reads" --> SNAPSHOTS
    PIXELMATCH -- "on failure" --> PR_UPLOADS
```

**Testing Framework Architecture**
The testing infrastructure uses Jest. Visual tests are particularly critical, utilizing `pixelmatch` [package.json:109]() to compare the output of different renderers against stored snapshots. If a test fails in a CI environment, the diff images are saved to `.pr_uploads/visual/` for debugging. For details, see [Visual Testing Framework](#2.2).

Sources: [package.json:48-52, 109]()

## Package Management and Exports

PixiJS uses a sophisticated package export system to provide multiple entry points and support different environments.

| Export Path | Purpose | Environment | Source Entry |
|-------------|---------|-------------|--------------|
| `.` | Main library entry | Universal | `src/index.ts` |
| `./browser` | Browser-optimized | Browser | `src/bundle.browser.ts` [package.json:132]() |
| `./webworker` | Web Worker support | Worker | `src/bundle.webworker.ts` [package.json:188]() |
| `./math-extras` | Extended math utils | Universal | `src/bundle.math-extras.ts` [package.json:138]() |
| `./unsafe-eval` | CSP-compliant eval | Universal | `src/bundle.unsafe-eval.ts` [package.json:146]() |

**Bundle Configuration**
The `package.json` defines a `bundles` array that maps source entry points to distribution targets [package.json:130-191](). This configuration drives the `build.mts` script to generate specialized versions of the library, such as `dist/pixi.mjs` for modern browsers and `dist/webworker.mjs` for offscreen rendering [package.json:133, 189](). For details, see [Build Configuration](#2.1).

Sources: [package.json:130-191]()

## Build Output Structure

The build system generates multiple output directories with different purposes and target audiences.

Title: Directory Mapping (Code Entity Space)
```mermaid
flowchart TD
    ROOT["/ (Project Root)"]
    
    ROOT --> SRC_DIR["src/ (TypeScript Sources)"]
    ROOT --> LIB_DIR["lib/ (Compiled Modules)"]
    ROOT --> DIST_DIR["dist/ (Bundled Assets)"]
    ROOT --> S3_DIR[".s3_uploads/ (Release Staging)"]
    ROOT --> PR_DIR[".pr_uploads/ (CI Artifacts)"]

    LIB_DIR --> INDEX_MJS["index.mjs (ESM Entry)"]
    LIB_DIR --> INDEX_JS["index.js (CJS Entry)"]
    LIB_DIR --> INDEX_DTS["index.d.ts (Types)"]

    DIST_DIR --> BUNDLE_JS["pixi.js (UMD)"]
    DIST_DIR --> BUNDLE_MJS["pixi.mjs (ESM Bundle)"]
    
    S3_DIR --> DOCS_DIR["docs/ (Typedoc Output)"]
    PR_DIR --> VIS_DIFFS["visual/ (Test Failures)"]
```

**Output Directory Structure**
- `lib/`: Contains the compiled TypeScript files in both CommonJS and ESM formats, preserving the source structure for fine-grained imports [package.json:20-22]().
- `dist/`: Contains the final minified bundles intended for CDNs and direct browser usage [package.json:31]().
- `.s3_uploads/`: A staging area for files that will be uploaded to S3 during the release process, including documentation and bundles [.gitignore:54-56]().
- `.pr_uploads/`: A temporary directory for artifacts generated during pull request checks, such as visual test diff images [.gitignore:51-53]().

Sources: [package.json:20-22, 31](), [.gitignore:34-36, 51-56]()

## Quality Assurance Pipeline

The QA pipeline ensures code quality through multiple automated checks that run both locally and in CI environments.

**Quality Assurance Integration**
The project uses `husky` for git hooks [package.json:101]() and `lint-staged` to run `eslint` on changed files [package.json:57-59](). The CI pipeline, defined in GitHub Workflows, executes unit tests, visual tests, and type checking on every push and pull request [.github/workflows/pull-unit.yml:1-30](), [.github/workflows/pull-visuals.yml:1-24](). The release process is fully automated, including publishing to NPM and deploying to S3 [.github/workflows/release.yml:1-65]().

Sources: [package.json:57-59, 101](), [.github/workflows/release.yml:1-65](), [.github/workflows/push.yml:1-46](), [.github/workflows/pull-unit.yml:1-30](), [.github/workflows/pull-visuals.yml:1-24]()

---

