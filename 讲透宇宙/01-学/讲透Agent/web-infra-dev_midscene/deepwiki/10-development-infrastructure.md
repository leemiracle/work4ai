<!-- source: DeepWiki mcp.deepwiki.com · repo web-infra-dev/midscene · page 10 Development Infrastructure · fetched 2026-11-13 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ai-unit-test.yml](.github/workflows/ai-unit-test.yml)
- [.github/workflows/ai.yml](.github/workflows/ai.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [apps/site/rstest.config.ts](apps/site/rstest.config.ts)
- [apps/site/scripts/github-stars.ts](apps/site/scripts/github-stars.ts)
- [apps/site/tests/github-stars.test.ts](apps/site/tests/github-stars.test.ts)
- [packages/android-playground/rstest.config.ts](packages/android-playground/rstest.config.ts)
- [packages/core/rslib.config.ts](packages/core/rslib.config.ts)

</details>



This document describes the development tools, build processes, testing infrastructure, and documentation systems that support Midscene development. It covers the monorepo build configuration, package management, quality assurance systems, the documentation site architecture, and environment variable conventions.

For information about the package structure and dependencies, see [Monorepo Structure and Package Organization](#3). For details about testing approaches in specific packages, see [Testing Infrastructure and Quality Assurance](#10.2).

---

## Overview

Midscene uses a monorepo architecture managed by `pnpm` workspaces with Nx for task orchestration. All packages are built using `rslib`, generating multiple output formats (CommonJS, ESM, TypeScript declarations). The development infrastructure includes:

- **Build System**: pnpm workspaces + Nx + rslib with multi-format output.
- **Testing**: Vitest for unit tests, Playwright for e2e tests, and specialized evaluation for AI benchmarks.
- **Documentation**: Rspress-based multilingual site with a plugin architecture for i18n and SEO.
- **CI/CD**: GitHub Actions workflows for automated linting, unit testing, AI evaluation, and automated releases.
- **Studio Infrastructure**: Specialized packaging for the Electron-based Midscene Studio app.

---

## Build System and Monorepo Management

### Workspace Configuration

The monorepo uses pnpm workspaces with packages organized under `packages/` and `apps/` directories. Midscene requires specific Node and pnpm versions for consistency across development environments, currently targeting Node.js 24.13.0 and pnpm 9.3.0 [[.github/workflows/ci.yml:41-46]]().

### Nx Task Orchestration

Nx manages parallel task execution, dependency ordering, and caching. Common tasks are defined at the root level and executed across multiple packages.

| Task Command | Description | Target Packages |
|---|---|---|
| `pnpm run build` | Build all packages in dependency order [[.github/workflows/ci.yml:76]]() | All packages |
| `pnpm run test` | Run unit tests via Vitest [[CONTRIBUTING.md:191]]() | Package-specific |
| `pnpm run test:ai` | Run AI-powered integration tests [[.github/workflows/ai-unit-test.yml:79]]() | core, web, cli, etc. |
| `pnpm run e2e` | Execute Playwright e2e tests [[.github/workflows/ai.yml:94]]() | @midscene/web |
| `pnpm run lint` | Format and lint codebase via Biome [[.github/workflows/lint.yml:42]]() | All files |

**Sources**: [[.github/workflows/ci.yml:76]](), [[.github/workflows/ai.yml:94]](), [[.github/workflows/ai-unit-test.yml:79]](), [[CONTRIBUTING.md:191-193]]()

### Build and CI Coordination

The build system ensures that shared dependencies like `@midscene/shared` and `@midscene/core` are linked correctly via pnpm workspaces [[CONTRIBUTING.md:54]](). CI workflows often build specific project subsets to optimize execution time, such as `@midscene/report`, `@midscene/web`, and `@midscene/cli` for web E2E tests [[.github/workflows/ai.yml:89]](). The `rslib` build tool is used for packages like `@midscene/core` to produce CommonJS and ESM outputs, along with TypeScript declaration files [[packages/core/rslib.config.ts:25-50]](). It also includes plugins for type checking and synchronizing report templates [[packages/core/rslib.config.ts:66]]().

Title: Build and CI Coordination
```mermaid
graph LR
    subgraph "Build_Phase"
        ["pnpm_install"]
        ["nx_build_core"]
        ["nx_build_web"]
        ["nx_build_cli"]
    end
    
    subgraph "Validation_Phase"
        ["biome_lint"]
        ["vitest_unit"]
        ["playwright_e2e"]
    end
    
    subgraph "CI_Workflows"
        ["ci_yml"]
        ["ai_unit_test_yml"]
        ["ai_yml"]
        ["lint_yml"]
    end
    
    ["lint_yml"] --> ["biome_lint"]
    ["ci_yml"] --> ["pnpm_install"]
    ["ci_yml"] --> ["vitest_unit"]
    ["ai_unit_test_yml"] --> ["nx_build_core"]
    ["ai_unit_test_yml"] --> ["vitest_unit"]
    ["ai_yml"] --> ["nx_build_web"]
    ["ai_yml"] --> ["playwright_e2e"]
```

**Sources**: [[.github/workflows/ai.yml:89-94]](), [[.github/workflows/ci.yml:76-124]](), [[.github/workflows/lint.yml:42]](), [[packages/core/rslib.config.ts:25-50]](), [[packages/core/rslib.config.ts:66]](), [[CONTRIBUTING.md:54]]()

For details, see [Build System and Monorepo Management](#10.1).

---

## Testing Infrastructure and Quality Assurance

### Test Execution Architecture

Midscene employs a multi-layered testing strategy including unit tests, AI-specific unit tests, and E2E browser automation. Vitest is the primary runner for unit tests [[CONTRIBUTING.md:191]](), while Playwright handles browser-integrated end-to-end flows [[.github/workflows/ai.yml:79-94]](). Specialized infrastructure exists for testing Midscene Studio in headless Linux environments using `xvfb-run` [[.github/workflows/studio-headless-linux.yml:117]](). Unit tests are organized within a `tests` folder in each package [[CONTRIBUTING.md:230]]().

### AI Evaluation and Benchmarking

Midscene includes a dedicated evaluation infrastructure to measure model performance. CI workflows specifically handle these evaluations separately to manage token costs and execution time [[.github/workflows/ai-unit-test.yml:1-35]](). Coverage reports for AI tests are generated and summarized for GitHub Actions using `scripts/github-coverage-summary.js` [[.github/workflows/ai-unit-test.yml:107]](). The `@midscene/evaluation` package is used for benchmark integration, though specific details are not provided in the current context. Visual regression testing is also part of the quality assurance process, as indicated by the `playwright-report` and `blob-report` entries in `.gitignore` [[.gitignore:98-99]]().

**Sources**: [[.github/workflows/ai.yml:79-94]](), [[.github/workflows/ai-unit-test.yml:1-35]](), [[.github/workflows/ai-unit-test.yml:107]](), [[.github/workflows/studio-headless-linux.yml:117]](), [[CONTRIBUTING.md:191]](), [[CONTRIBUTING.md:230]](), [[.gitignore:98-99]]()

For details, see [Testing Infrastructure and Quality Assurance](#10.2).

---

## Documentation System

### Rspress Site Architecture

The documentation site in `apps/site` is built with **Rspress** [[apps/site/package.json:24]]().

- **I18n Support**: Midscene maintains bilingual documentation in English and Chinese.
- **Plugin Architecture**: The site uses plugins for client-side redirects, sitemaps, and LLM-friendly exports [[apps/site/package.json:25-27]]().
- **Theme Customization**: Custom components like `ModelConfigTabs` and `BenchmarkReportPreview` are integrated into the Rspress theme [[apps/site/theme/index.tsx:1-12]]().
- **Production Build**: Production builds fetch GitHub star counts and perform search metadata checks [[apps/site/package.json:8]](), [[apps/site/tests/github-stars.test.ts:15-27]](). The `getGitHubStars` function handles fetching and formatting star counts, with retry logic and strict mode for production builds [[apps/site/scripts/github-stars.ts:63-90]]().

**Sources**: [[apps/site/package.json:8]](), [[apps/site/package.json:24-27]](), [[apps/site/theme/index.tsx:1-12]](), [[apps/site/tests/github-stars.test.ts:15-27]](), [[apps/site/scripts/github-stars.ts:63-90]]()

For details, see [Documentation System](#10.3).

---

## Environment Configuration and Model Setup

Midscene relies on environment variables for AI model configuration and CI behavior.

### Model Configuration Variables
To run AI-related tests or development, environment variables are required to point to the desired LLM provider.

- `MIDSCENE_MODEL_API_KEY`: The API key for the LLM provider [[.github/workflows/ai.yml:33]]().
- `MIDSCENE_MODEL_BASE_URL`: The base URL for the model service [[.github/workflows/ai.yml:34]]().
- `MIDSCENE_MODEL_NAME`: The specific model to use [[.github/workflows/ai.yml:35]]().
- `MIDSCENE_MODEL_FAMILY`: Specifies the model family (e.g., `doubao`, `openai`) [[.github/workflows/ai.yml:36]]().

### Reasoning Settings
The `MIDSCENE_MODEL_RETRY_COUNT` and `MIDSCENE_MODEL_RETRY_INTERVAL` variables control the retry behavior for AI model calls, typically set to "2" retries with a "60000" ms interval in CI environments [[.github/workflows/ai.yml:37-38]]().

### Proxy Configuration
While not explicitly detailed in the provided files, proxy configuration for AI model calls would typically be handled through the `MIDSCENE_MODEL_BASE_URL` or other environment variables that direct network traffic.

### CI and Runtime Variables
- `CI`: Set to `1` in GitHub Actions to adjust behavior [[.github/workflows/ai.yml:42]]().
- `MIDSCENE_REPORT_QUIET`: Set to `true` in CI to suppress verbose report logging [[.github/workflows/ai.yml:39]]().
- `NX_ISOLATE_PLUGINS`: Set to `false` to avoid intermittent Nx plugin worker IPC startup failures on self-hosted runners [[.github/workflows/ai.yml:41]]().

Title: Environment Configuration Mapping
```mermaid
graph TD
    subgraph "Env_Vars"
        ["MIDSCENE_MODEL_API_KEY"]
        ["MIDSCENE_MODEL_NAME"]
        ["MIDSCENE_MODEL_FAMILY"]
        ["MIDSCENE_MODEL_RETRY_COUNT"]
        ["MIDSCENE_MODEL_RETRY_INTERVAL"]
        ["MIDSCENE_REPORT_QUIET"]
        ["NX_ISOLATE_PLUGINS"]
        ["CI"]
    end

    subgraph "System_Components"
        ["ModelConfigManager"]
        ["AI_Service_Layer"]
        ["Agent_Planning"]
        ["CI_Workflows"]
        ["Nx_Task_Runner"]
    end

    ["MIDSCENE_MODEL_API_KEY"] --> ["AI_Service_Layer"]
    ["MIDSCENE_MODEL_NAME"] --> ["ModelConfigManager"]
    ["MIDSCENE_MODEL_FAMILY"] --> ["ModelConfigManager"]
    ["MIDSCENE_MODEL_RETRY_COUNT"] --> ["AI_Service_Layer"]
    ["MIDSCENE_MODEL_RETRY_INTERVAL"] --> ["AI_Service_Layer"]
    ["MIDSCENE_REPORT_QUIET"] --> ["CI_Workflows"]
    ["NX_ISOLATE_PLUGINS"] --> ["Nx_Task_Runner"]
    ["CI"] --> ["CI_Workflows"]
    ["ModelConfigManager"] --> ["Agent_Planning"]
```

**Sources**: [[.github/workflows/ai.yml:33-42]](), [[.github/workflows/ai-unit-test.yml:40-48]]()

For details, see [Environment Configuration and Model Setup](#10.4).

---

