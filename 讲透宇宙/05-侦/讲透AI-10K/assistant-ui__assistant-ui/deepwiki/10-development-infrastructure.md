<!-- source: DeepWiki mcp.deepwiki.com · repo assistant-ui/assistant-ui · page 10 Development Infrastructure · fetched 2026-11-19 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/config.json](.changeset/config.json)
- [.github/workflows/autofix.yaml](.github/workflows/autofix.yaml)
- [.github/workflows/changeset-semver-check.yaml](.github/workflows/changeset-semver-check.yaml)
- [.github/workflows/changeset.yaml](.github/workflows/changeset.yaml)
- [.github/workflows/claude-code-review.yml](.github/workflows/claude-code-review.yml)
- [.github/workflows/code-quality.yaml](.github/workflows/code-quality.yaml)
- [.github/workflows/npm-publish.yaml](.github/workflows/npm-publish.yaml)
- [.github/workflows/pypi-publish.yaml](.github/workflows/pypi-publish.yaml)
- [.github/workflows/python-tests.yaml](.github/workflows/python-tests.yaml)
- [.github/workflows/registry.yaml](.github/workflows/registry.yaml)
- [.github/workflows/traction.yaml](.github/workflows/traction.yaml)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/registry/package.json](apps/registry/package.json)
- [examples/with-cloud/package.json](examples/with-cloud/package.json)
- [examples/with-external-store/package.json](examples/with-external-store/package.json)
- [examples/with-ffmpeg/package.json](examples/with-ffmpeg/package.json)
- [examples/with-langgraph/package.json](examples/with-langgraph/package.json)
- [examples/with-react-hook-form/package.json](examples/with-react-hook-form/package.json)
- [package.json](package.json)
- [packages/x-changelog/index.mjs](packages/x-changelog/index.mjs)
- [packages/x-changelog/package.json](packages/x-changelog/package.json)
- [scripts/generate-api-surface.mjs](scripts/generate-api-surface.mjs)
- [scripts/generate-api-surface.test.mjs](scripts/generate-api-surface.test.mjs)

</details>



This document provides an overview of the development infrastructure that supports the assistant-ui monorepo, including the repository structure, build orchestration, and automated deployment pipelines. The infrastructure is designed to support multiple packages, applications, and examples while maintaining efficient build times and code quality.

For detailed information about specific subsystems:
- Monorepo organization and dependency management: see [Monorepo Structure and Package Management](#10.1)
- Build configuration and task execution: see [Build System (Turborepo)](#10.2)
- Automated workflows and publishing: see [CI/CD Pipeline](#10.3)

---

## Repository Architecture

The repository follows a `pnpm` workspace-based monorepo pattern [package.json:41](). It enforces a strict build pipeline using Turborepo [package.json:38]() and maintains a clear separation between core library logic, framework-specific adapters, and documentation. The infrastructure includes specialized tools for API surface monitoring [package.json:13-16]() and resource memoization checks for the React Compiler via `check:resource-memo` [package.json:18]().

### Monorepo Logical Structure

The following diagram maps the physical directory structure to the logical package ecosystem, highlighting key dependencies and the role of the documentation and registry apps.

```mermaid
graph TB
    subgraph "Repository_Root"
        RootPkg["package.json"]
        TurboConfig["turbo.json"]
        PNPMWS["pnpm-workspace.yaml"]
    end
    
    subgraph "packages_Libraries"
        React["packages/react (@assistant-ui/react)"]
        UI["packages/ui (@assistant-ui/ui)"]
        Stream["packages/assistant-stream (assistant-stream)"]
        AISDK["packages/react-ai-sdk (@assistant-ui/react-ai-sdk)"]
        LangGraph["packages/react-langgraph (@assistant-ui/react-langgraph)"]
        Store["packages/store (@assistant-ui/store)"]
    end
    
    subgraph "apps_Internal_Apps"
        Docs["apps/docs (@assistant-ui/docs)"]
        Registry["apps/registry (@assistant-ui/shadcn-registry)"]
    end
    
    subgraph "examples_Templates"
        ExLangGraph["examples/with-langgraph"]
        ExHookForm["examples/with-react-hook-form"]
        ExExternalStore["examples/with-external-store"]
        ExFFMPEG["examples/with-ffmpeg"]
    end
    
    RootPkg -->|manages| React
    RootPkg -->|manages| Docs
    
    Docs -."workspace:*" .-> React
    Docs -."workspace:*" .-> Stream
    Docs -."workspace:*" .-> AISDK
    Docs -."workspace:*" .-> UI
    Docs -."workspace:*" .-> Store
    
    Registry -."workspace:*" .-> UI
    Registry -."workspace:*" .-> React
    
    ExLangGraph -."workspace:*" .-> React
    ExHookForm -."workspace:*" .-> React
    ExExternalStore -."workspace:*" .-> React
    ExFFMPEG -."workspace:*" .-> React
```

Sources: [apps/docs/package.json:20-34](), [apps/registry/package.json:16-20](), [examples/with-react-hook-form/package.json:13-17](), [examples/with-langgraph/package.json:12-15](), [package.json:1-41]()

---

## Build System Overview

The build system uses **Turborepo** to orchestrate tasks across the monorepo with dependency-aware execution and caching.

### Task Orchestration

The `turbo.json` file defines the primary task pipeline. The `build` task is configured to depend on the build of its dependencies (`^build`) and produces artifacts in `dist/**`, `.next/**`, and `generated/**` directories. It also manages environment variables for specific integrations like `OPENAI_*` and `ASSISTANT_*`.

```mermaid
graph LR
    subgraph "Turbo_Task_Pipeline"
        Build["build"]
        Lint["lint"]
        Test["test"]
        TestRC["test:react-compiler"]
    end
    
    Build -->|dependsOn| DepBuild["^build"]
    Test -->|dependsOn| Build
    TestRC -->|dependsOn| Build
    Lint -->|uses| Oxlint["oxlint"]
```

Sources: [package.json:12](), [package.json:17](), [package.json:23-24]()

### Build Configuration Details

| Task | Command | Description |
|------|---------|-------------|
| `build` | `turbo build` | Compiles all packages and apps with output caching [package.json:12](). |
| `lint` | `pnpm exec oxlint` | Runs high-performance linting using `oxlint` and `oxfmt` [package.json:17-20](). |
| `test` | `turbo test` | Runs unit tests, including specialized `test:react-compiler` runs [package.json:23-24](). |
| `api-surface` | `node scripts/generate-api-surface.mjs` | Generates/checks public API surface to prevent breaking changes [package.json:13-16](). |
| `docs:dev` | `turbo run dev --filter=@assistant-ui/docs` | Runs the documentation site in development mode [package.json:9](). |

---

## CI/CD Pipeline Overview

The repository utilizes GitHub Actions to manage the lifecycle of the codebase, from quality checks to automated releases and AI-assisted reviews.

### Workflow Event Flow

This diagram bridges high-level CI/CD concepts with specific scripts and tools used to maintain quality and release velocity.

```mermaid
graph TD
    subgraph "GitHub_Actions_Workflows"
        ChangesetWorkflow[".github/workflows/changeset.yaml"]
        CodeQuality[".github/workflows/code-quality.yaml"]
        ClaudeCodeReview[".github/workflows/claude-code-review.yml"]
        NPMPublish[".github/workflows/npm-publish.yaml"]
    end

    subgraph "Triggers"
        PushMain[("Push to main branch")]
        PullRequest[("Pull Request events")]
        DispatchNPM[("repository_dispatch: npm-publish")]
    end

    subgraph "Key_Tools_and_Scripts"
        ChangesetsCLI["changeset version / publish"]
        OxlintOxfmt["oxlint / oxfmt"]
        ClaudeAI["Claude Code Review"]
        APICheck["scripts/check-api-surface.mjs"]
        ReactCompCheck["pnpm check:resource-memo"]
    end

    PushMain --> ChangesetWorkflow
    PushMain --> CodeQuality

    PullRequest --> CodeQuality
    PullRequest --> ClaudeCodeReview

    DispatchNPM --> NPMPublish

    ChangesetWorkflow --> ChangesetsCLI
    CodeQuality --> OxlintOxfmt
    CodeQuality --> APICheck
    CodeQuality --> ReactCompCheck
    ClaudeCodeReview --> ClaudeAI
```

Sources: [package.json:10-11](), [package.json:17-21](), [.github/workflows/changeset.yaml:1-50](), [.github/workflows/code-quality.yaml:1-72](), [.github/workflows/claude-code-review.yml:1-68]()

### Key Release & Quality Workflows
1.  **Release Management**: Uses **Changesets** to manage semver. The `ci:version` script handles versioning and lockfile updates [.github/workflows/changeset.yaml:47](), [package.json:10]().
2.  **Automated Publishing**: The `ci:publish` script builds packages and publishes to npm via Changesets [package.json:11]().
3.  **Code Quality**: Uses `oxlint` for linting and `oxfmt` for formatting to ensure high-speed feedback loops [.github/workflows/code-quality.yaml:67-68]().
4.  **AI Code Review**: A sophisticated Claude-powered review system (`claude-code-review.yml`) enforces implementation standards (correctness, security, performance) and `AGENTS.md` conventions [.github/workflows/claude-code-review.yml:48-61]().
5.  **Template Synchronization**: The `sync-templates.sh` script ensures that example templates remain consistent with core library changes [.github/workflows/code-quality.yaml:96](), [package.json:22]().
6.  **Dependency Maintenance**: The `deps:update` script automates major dependency upgrades, deduplication, and generates corresponding changesets [package.json:28]().
7.  **Monorepo Health**: The `cleanup-monorepo.sh` script provides a utility for resetting the workspace state [package.json:8]().

Sources: [package.json:7-29](), [.github/workflows/changeset.yaml:1-138](), [.github/workflows/code-quality.yaml:1-152](), [.github/workflows/claude-code-review.yml:1-75]()

---

