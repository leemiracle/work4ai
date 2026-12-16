<!-- source: DeepWiki mcp.deepwiki.com · repo jackwener/OpenCLI · page 10 Contributing · fetched 2026-11-13 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-chrome/action.yml](.github/actions/setup-chrome/action.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/build-extension.yml](.github/workflows/build-extension.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/doc-check.yml](.github/workflows/doc-check.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/e2e-headed.yml](.github/workflows/e2e-headed.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [TESTING.md](TESTING.md)
- [clis/_shared/auth-regressions.test.js](clis/_shared/auth-regressions.test.js)
- [clis/indeed/indeed.test.js](clis/indeed/indeed.test.js)
- [clis/jd/item.test.js](clis/jd/item.test.js)
- [docs/adapters/browser/apple-podcasts.md](docs/adapters/browser/apple-podcasts.md)
- [docs/adapters/browser/barchart.md](docs/adapters/browser/barchart.md)
- [docs/adapters/browser/boss.md](docs/adapters/browser/boss.md)
- [docs/adapters/browser/chaoxing.md](docs/adapters/browser/chaoxing.md)
- [docs/adapters/browser/jimeng.md](docs/adapters/browser/jimeng.md)
- [docs/developer/contributing.md](docs/developer/contributing.md)
- [docs/developer/testing.md](docs/developer/testing.md)
- [docs/developer/yaml-adapter.md](docs/developer/yaml-adapter.md)
- [tests/e2e/auth-contract.test.ts](tests/e2e/auth-contract.test.ts)
- [tests/e2e/browser-ax-chrome.test.ts](tests/e2e/browser-ax-chrome.test.ts)
- [tests/e2e/daemon-transport.test.ts](tests/e2e/daemon-transport.test.ts)
- [tests/e2e/helpers.ts](tests/e2e/helpers.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



This page provides a high-level guide for developers and AI agents looking to contribute to the OpenCLI ecosystem. It covers the environment setup, testing standards, code organization, and the general workflow for adding new features or adapters.

OpenCLI is designed to be highly modular, separating the core execution engine from the site-specific adapters. Contributions typically fall into two categories: **Core Engine** improvements (CLI logic, daemon, browser bridge) and **Adapter Development** (adding support for new websites).

For details on setting up your local workspace, see [Development Setup](#10.1). For details on the test suites and continuous integration gates, see [Testing Infrastructure](#10.2).

## Development Environment and Code Organization

Setting up the development environment requires Node.js (v22 or later) and a Chromium-based browser [CONTRIBUTING.md:12-13](). The codebase is structured into distinct directories separating core runtimes, site-specific commands, browser extension code, and autonomous research utilities.

### Code Organization

| Directory | Purpose |
| :--- | :--- |
| `src/` | Core logic: execution engine (`src/execution.ts`), discovery, registry (`src/registry.ts`), and pipeline execution (`src/pipeline/`) [TESTING.md:9-9](). |
| `clis/` | Built-in site-specific adapters (e.g., `clis/twitter/` or `clis/hackernews/top.js`) [CONTRIBUTING.md:63-63](). |
| `extension/` | Source code for the Chrome Extension (Browser Bridge, Manifest V3) [.github/workflows/build-extension.yml:8-8](). |
| `autoresearch/` | Autonomous improvement system, task definitions, and evaluation loops [vitest.config.ts:8-63](). |
| `tests/` | E2E, smoke, and transport test suites [TESTING.md:12](). |

Sources: [CONTRIBUTING.md:38-39](), [.github/workflows/ci.yml:44-51](), [.github/workflows/build-extension.yml:12-14](), [vitest.config.ts:8-63]()

## Testing Infrastructure

OpenCLI employs a multi-tier testing strategy powered by **Vitest** (`vitest.config.ts`) [vitest.config.ts:6-65](). Tests are categorized across execution projects to balance speed, isolation, and real-browser coverage.

### Test Categories

| Project | Location | Description |
| :--- | :--- | :--- |
| `unit` | `src/**/*.test.ts` | Tests core logic, argument parsing, output formatters, and runtime error classification [vitest.config.ts:11-12](). |
| `extension` | `extension/src/**/*.test.ts` | Validates the Browser Bridge extension behavior using mocked Chrome APIs [vitest.config.ts:19-20](). |
| `adapter` | `clis/**/*.test.{ts,js}` | Focuses on site response parsing, data normalization, and command wiring [vitest.config.ts:26-27](). |
| `e2e-fixed-port` | `tests/e2e/browser-tabs.test.ts`, `tests/e2e/daemon-transport.test.ts` | Validates the real daemon process and browser tab management protocols under a fixed port [vitest.config.ts:33-34](). |
| `e2e` | `tests/e2e/*.test.ts` | Runs offline CLI commands, management flows, and optional authenticated live-site tests [vitest.config.ts:41-51](). |
| `smoke` | `tests/smoke/**/*.test.ts` | Verifies public API health and command registrations without requiring Chrome [vitest.config.ts:58-59](). |

For details on test helpers, JSDOM mocks, and runner options, see [Testing Infrastructure](#10.2).

Sources: [vitest.config.ts:6-65](), [docs/developer/testing.md:5-15]()

## Adapter Development Workflow

Adding a new site adapter follows a strict lifecycle, combining declarative pipelines for data-fetching or programmatic `func()` routines for complex interactions [CONTRIBUTING.md:28-107]().

### From Natural Language to Adapter Code
This diagram maps how a user's high-level requirement translates into registry entities and built-in adapter modules.

User Intent to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Goal: 'Fetch Trending Posts on MySite'"]
    end

    subgraph "Registry Entities"
        E["cli({...}) registration in src/registry.ts"]
        F["Strategy.PUBLIC enum"]
        G["pipeline: [{ fetch: ... }, { map: ... }]"]
    end

    subgraph "Code Entity Space"
        H["clis/mysite/trending.js"]
        I["cli-manifest.json entry via build-manifest"]
    end

    A --> E
    E --> G
    F --> G
    G --> H
    H --> I
```
Sources: [CONTRIBUTING.md:37-60](), [src/registry.ts:1-50]()

### Adapter Guidelines
- **Positional vs Named Arguments**: Use positional arguments for primary required targets (e.g., query, symbol, ID, URL) and named options (`--flag`) for modifiers like limits, sorts, or output formats [CONTRIBUTING.md:127-134]().
- **Typed Errors**: Normalize expected failures to `CliError` subclasses (e.g., `AuthRequiredError`, `EmptyResultError`, `CommandExecutionError`, `TimeoutError`) rather than throwing raw `Error` objects [docs/developer/contributing.md:33-33]().
- **Manifest Synchronization**: Always run `npm run build` after adding or editing adapters to regenerate `cli-manifest.json` [.github/workflows/ci.yml:41-48]().

Sources: [CONTRIBUTING.md:125-153](), [docs/developer/contributing.md:32-68]()

## Continuous Integration and PR Expectations

OpenCLI uses GitHub Actions to enforce strict build gates, static code conventions, and multi-platform testing [:.github/workflows/ci.yml:1-141]().

### CI/CD Pipeline Flow
This diagram illustrates the relationship between developer commits, workflow triggers, and automated verification checks.

Developer Action to CI Workflow Mapping
```mermaid
graph LR
    subgraph "Developer Actions"
        A["git push (main / dev)"]
        B["git tag (v*)"]
    end

    subgraph "GitHub Workflows"
        CI_WF["ci.yml"]
        E2E_WF["e2e-headed.yml"]
        REL_WF["release.yml"]
    end

    subgraph "CI Gates & Jobs"
        T_CHECK["npm run build & tsc --noEmit"]
        MANIFEST_CHK["Check cli-manifest.json sync"]
        LINT_CHK["Silent column drop & typed error lints"]
        UNIT_J["unit-test (Vitest shards)"]
        AX_SMOKE["AX Chrome smoke (Linux xvfb)"]
        PUB_J["npm publish & extension package"]
    end

    A --> CI_WF
    A --> E2E_WF
    B --> REL_WF

    CI_WF --> T_CHECK
    CI_WF --> MANIFEST_CHK
    CI_WF --> LINT_CHK
    CI_WF --> UNIT_J
    E2E_WF --> AX_SMOKE
    REL_WF --> PUB_J
```
Sources: [.github/workflows/ci.yml:1-141](), [.github/workflows/e2e-headed.yml:1-93](), [.github/workflows/release.yml:1-75]()

### Pull Request Expectations
1. **Branching & Commits**: Use [Conventional Commits](https://www.conventionalcommits.org/) (e.g., `feat(twitter): add thread command`) [CONTRIBUTING.md:172-182]().
2. **Build and Manifest Health**: Ensure `npm run build` passes locally and leaves no uncommitted changes in `cli-manifest.json` [.github/workflows/ci.yml:41-48]().
3. **Lint Gates**: Verify that changes adhere to the silent column drop baseline and typed-error lint rules [CONTRIBUTING.md:53-62]().
4. **Test Coverage**: Include unit or adapter tests corresponding to your changes under `src/**/*.test.ts` or `clis/**/*.test.js` [vitest.config.ts:11-29]().

Sources: [.github/workflows/ci.yml:35-63](), [CONTRIBUTING.md:172-198](), [docs/developer/contributing.md:101-120]()

---

