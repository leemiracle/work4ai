<!-- source: DeepWiki mcp.deepwiki.com · repo citrolabs/ego-lite · page 6 Build, Testing, and CI/CD · fetched 2026-11-19 -->

# Build, Testing, and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release.yml](.github/release.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [package/ego-browser/scripts/build.mjs](package/ego-browser/scripts/build.mjs)
- [package/ego-browser/scripts/extract-help-docs.mjs](package/ego-browser/scripts/extract-help-docs.mjs)
- [package/ego-browser/src/help-runtime.test.mjs](package/ego-browser/src/help-runtime.test.mjs)
- [package/ego-browser/src/help-runtime.ts](package/ego-browser/src/help-runtime.ts)

</details>



This page provides a high-level overview of the `ego-lite` build pipeline, the automated testing infrastructure, and the GitHub Actions workflows that manage continuous integration and releases. The project utilizes a modern Node.js 22 stack with a two-phase build process to produce a single-file ESM artifact and a packaged agent skill.

## Build Pipeline Overview

The build process is orchestrated by `package/ego-browser/scripts/build.mjs`. It is designed to be idempotent and safe for concurrent environments by using a lockfile mechanism `.build.lock` [package/ego-browser/scripts/build.mjs:32-42]().

The pipeline follows two distinct phases:
1.  **Transpilation**: `esbuild` is used to transpile all TypeScript source files in `src/` and `scripts/` into the `dist/` directory [package/ego-browser/scripts/build.mjs:58-66](). This phase does not bundle dependencies but prepares the individual modules for the test runner.
2.  **Bundling**: `rollup` takes the entry point at `src/index.ts` and bundles it along with its dependencies into a single, executable ESM file at `dist/out/index.js` [package/ego-browser/scripts/build.mjs:68-85]().

A critical post-processing step involves `extractHelpDocs` from `scripts/extract-help-docs.mjs`. This script uses `acorn` to parse the bundled source and extract JSDoc comments for all exported helpers [package/ego-browser/scripts/extract-help-docs.mjs:19-28](). These are then injected back into the bundle, replacing the `__EGO_EMBEDDED_HELP_DOCS__` placeholder [package/ego-browser/scripts/build.mjs:96-119](). This ensures the `help()` runtime can function without needing to read its own source code from disk, which is necessary for environments where the source is not accessible (e.g., loaded from a `.pak` resource) [package/ego-browser/src/help-runtime.ts:19-26]().

Additionally, the build script synchronizes the agent-facing assets by copying the contents of the `skills/ego-browser` directory into the final output package [package/ego-browser/scripts/build.mjs:89]().

### Build Artifacts and Code Mapping

The following diagram illustrates how the build script transforms source entities into the final distributable structure.

**Build Transformation Flow**
```mermaid
graph TD
    subgraph "Source_Space_(TypeScript)"
        SRC["src/index.ts"]
        DRV["src/driver/*.ts"]
        LRN["src/learning/*.ts"]
        SKILL_SRC["skills/ego-browser/"]
    end

    subgraph "Build_Script_(build.mjs)"
        LOCK[".build.lock"]
        ESB["esbuild_(Transpile)"]
        ROL["rollup_(Bundle)"]
        DOCS["extractHelpDocs()"]
    end

    subgraph "Output_Space_(Artifacts)"
        DIST_OUT["dist/out/index.js_(Executable_ESM)"]
        DIST_SKILL["dist/out/ego-browser/_(Skill_Assets)"]
    end

    SRC --> ESB
    DRV --> ESB
    LRN --> ESB
    SRC --> ROL
    ESB -.-> ROL
    ROL --> DOCS
    DOCS --> DIST_OUT
    SKILL_SRC --> DIST_SKILL
    LOCK -.-> ESB
```
Sources: [package/ego-browser/scripts/build.mjs:45-90](), [package/ego-browser/scripts/extract-help-docs.mjs:1-19]()

For a detailed breakdown of the build configuration and the help documentation extraction, see [Build System and Testing](#6.1).

## Testing Infrastructure

The `ego-lite` test suite focuses on validating the runtime logic and the integrity of site-specific learning packs.

*   **Unit and Integration Tests**: Managed via the native Node.js test runner (`node --test`). Tests are colocated with source files as `*.test.mjs` [AGENTS.md:32-33](). These tests often use `__testing.setOverrides` to inject stubs for browser communication or use a `FakeEgo` double [AGENTS.md:59]().
*   **Help Runtime Verification**: Specific tests in `package/ego-browser/src/help-runtime.test.mjs` ensure that embedded documentation is correctly parsed and accessible to agents, even when the bundle is executed as an eval module [package/ego-browser/src/help-runtime.test.mjs:45-72]().
*   **Skill Validation**: A specialized script, `validate:site-skills` (aliased as `validate:learnings`), ensures that all site learning manifests and tools in `skills/ego-browser/learnings/` adhere to the required schema [CONTRIBUTING.md:111-112]().

For details on writing and running tests, see [Build System and Testing](#6.1).

## CI/CD Workflows

The project uses GitHub Actions to automate quality gates and the release process.

1.  **CI (ci.yml)**: Triggered on pushes to `dev`/`main` and pull requests. It runs `npm test` and `npm run validate:site-skills` [ .github/workflows/ci.yml:4-27](). 
2.  **Release Logic**: On tagged releases (`v*.*.*`), the CI workflow performs a safety check to ensure stable releases point to commits reachable from `main` [ .github/workflows/ci.yml:110-113](). It then packages the build into a ZIP archive [ .github/workflows/ci.yml:89-90]() and uses the GitHub API to generate release notes and upload the artifact [ .github/workflows/ci.yml:129-148]().

### CI/CD Pipeline Logic

The diagram below maps the GitHub Actions jobs to the internal scripts they execute.

**Workflow to Code Mapping**
```mermaid
graph LR
    subgraph "GitHub_Actions_(ci.yml)"
        TEST_JOB["job:_test"]
        REL_JOB["job:_release"]
    end

    subgraph "NPM_Scripts_(package.json)"
        NPM_TEST["npm_test"]
        NPM_VAL["npm_run_validate:site-skills"]
        NPM_BUILD["npm_run_build"]
    end

    subgraph "Filesystem_/_External"
        B_MJS["scripts/build.mjs"]
        ZIP["ego-browser-v*.zip"]
        GHR["GitHub_Release"]
    end

    TEST_JOB --> NPM_TEST
    TEST_JOB --> NPM_VAL
    REL_JOB --> NPM_BUILD
    NPM_BUILD --> B_MJS
    REL_JOB --> ZIP
    ZIP --> GHR
```
Sources: [.github/workflows/ci.yml:25-27](), [.github/workflows/ci.yml:49-50](), [.github/workflows/ci.yml:89-90](), [.github/workflows/ci.yml:140-147]()

For configuration details and release safety checks, see [GitHub Actions Workflows](#6.2).

---

