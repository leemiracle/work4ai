<!-- source: DeepWiki mcp.deepwiki.com · repo ChromeDevTools/chrome-devtools-mcp · page 6 Development Guide · fetched 2026-11-13 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [server.json](server.json)
- [src/utils/logger.ts](src/utils/logger.ts)
- [tests/roots.test.ts](tests/roots.test.ts)
- [tests/utils/files.test.ts](tests/utils/files.test.ts)
- [tests/utils/logger.test.ts](tests/utils/logger.test.ts)

</details>



This page serves as the parent section for contributors working on the `chrome-devtools-mcp` codebase. It covers high-level concepts for setting up your environment, building, testing, extending with new tools, utilizing testing mocks, and evaluating AI model performance. For end-user configuration and installation, see [Getting Started](#2). For architecture details, see [Architecture](#3).

---

## Contributor Requirements

Before submitting contributions, developers must review and adhere to project standards:
- **Contributor License Agreement (CLA)**: All contributions must be accompanied by a signed Google CLA [CONTRIBUTING.md:7-13]().
- **Community Guidelines**: The project follows Google's Open Source Community Guidelines [CONTRIBUTING.md:23-24]().
- **Code Reviews and Commits**: Changes are reviewed via GitHub pull requests [CONTRIBUTING.md:30-33](). Commit messages and PR titles must follow [Conventional Commits](https://www.conventionalcommits.org/) [CONTRIBUTING.md:37-38]().

Sources: [CONTRIBUTING.md:7-38]()

---

## Development Workflow Overview

The development lifecycle revolves around building TypeScript code, running test suites, regenerating documentation, and evaluating AI integration behavior.

**Developer Activity to Script Mapping**

```mermaid
flowchart TD
    A["CloneAndInstall"] --> B["npm ci"]
    B --> C["DevelopmentCycle"]
    C --> D["npm run build"]
    D --> E["tsc"]
    D --> F["scripts/post-build.ts"]
    C --> G["npm run test"]
    G --> D
    G --> H["scripts/test.js"]
    C --> I["npm run gen"]
    I --> D
    I --> J["scripts/generate-docs.ts"]
    C --> K["npm run eval"]
    K --> D
    K --> O["scripts/eval_gemini.ts"]
```
Sources: [tsconfig.json:1-13](), [CONTRIBUTING.md:72-79](), [scripts/post-build.ts:1-21]()

---

## Child Pages in This Section

For detailed technical guidance, see the following child pages:

- **6.1 Development Setup**: Cloning with submodules ([.gitmodules](), [scripts/prepare.ts](), [clean-submodules.ts]()), `tsconfig.json`, Prettier, ESLint configuration, and custom lint rules (`check-license`, `enforce-using`, `require-parsed-arguments`), alongside [AGENTS.md]() and [CONTRIBUTING.md]() conventions. For details, see [Development Setup](#6.1).
- **6.2 Building and Testing**: NPM scripts (`build`, `bundle`, `gen`, `test`), post-build DevTools mocks, the custom test runner [scripts/test.js](), snapshot testing setup, [tests/server.ts]() fixtures, and the GitHub Actions CI matrix. For details, see [Building and Testing](#6.2).
- **6.3 Creating New Tools**: Step-by-step workflow for implementing tools using `defineTool` vs `definePageTool`, Zod schemas, category annotations, handlers with `Context`/`Response`, tool registration in `tools.ts`, tests, and automatic documentation/CLI/metrics generation via [scripts/generate-docs.ts](), [generate-cli.ts](), and [update_metrics.ts](). For details, see [Creating New Tools](#6.3).
- **6.4 Testing Utilities and Mocks**: [tests/utils.ts]() helpers (`withBrowser`, `withMcpContext`, `runCli`), [tests/mocks.ts]() Sinon stub factories for Puppeteer/DevTools objects, fixtures, e2e tests, and snapshot conventions. For details, see [Testing Utilities and Mocks](#6.4).
- **6.5 AI Model Evaluation and Profiling**: [scripts/eval_gemini.ts]() and the `eval_scenarios` suite (input, console, network, CSS, cookies, page-id routing), `eval_result` reporting, plus [scripts/profile]() tooling and `count_tokens.ts`. For details, see [AI Model Evaluation and Profiling](#6.5).

Sources: [package.json:11-40](), [CONTRIBUTING.md:1-158]()

---

## Quick-Start Commands Reference

Commonly used maintenance and verification scripts defined in [package.json]() include:

| Task | Command | Description |
|---|---|---|
| Install dependencies | `npm ci` | Clean install of dependencies and submodules |
| Build project | `npm run build` | Compiles TypeScript and runs post-build mocks [package.json:16-16]() |
| Run test suite | `npm run test` | Executes tests via [scripts/test.js]() [package.json:24-24]() |
| Format codebase | `npm run format` | Runs ESLint and Prettier with auto-fix [package.json:18-18]() |
| Regenerate assets | `npm run gen` | Builds and updates CLI options, docs, and metrics [package.json:20-20]() |
| Run AI evaluation | `npm run eval` | Executes Gemini evaluation scenarios [package.json:36-36]() |

Sources: [package.json:11-40]()

---

---

