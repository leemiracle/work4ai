<!-- source: DeepWiki mcp.deepwiki.com · repo Arize-ai/phoenix · page 6 Development & Deployment · fetched 2026-11-19 -->

# Development & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/config.toml](.codex/config.toml)
- [.codex/hooks.json](.codex/hooks.json)
- [.codex/hooks/run_changed_file_checks.sh](.codex/hooks/run_changed_file_checks.sh)
- [.gitignore](.gitignore)
- [.vscode/extensions.json](.vscode/extensions.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)

</details>



This page provides an overview of the development workflows, testing strategies, continuous integration and delivery (CI/CD) pipelines, release management, Kubernetes deployment architectures, documentation systems, agent plugin distribution, and agentic PR automation for the Phoenix monorepo. As a parent overview, it summarizes operational concerns across Python and TypeScript environments, linking to dedicated child pages for deep technical details.

---

## 6.1. Development Workflow & Tooling

Development at Phoenix relies on a unified workspace configuration supporting Python (`uv`, `tox`, `Makefile`) and TypeScript (`pnpm`, Vite, Relay) ecosystems [DEVELOPMENT.md:32-56](). Developers set up their environments by executing `uv sync --all-extras --all-packages` for Python dependencies and `pnpm install` alongside `pnpm build` under the `js/` directory for the React frontend [DEVELOPMENT.md:36-49](). Process orchestration is managed locally via `dekit` through `pnpm dev`, which spins up the FastAPI server, Vite dev server, and trace generator concurrently with hot-reloading [DEVELOPMENT.md:43-58](). Automated code checks and pre-commit hooks are enforced using `ruff` and custom hook scripts under `.codex/hooks/` [.codex/hooks/run_changed_file_checks.sh:75-100]().

For details on setting up your environment, pre-commit hooks, code formatting, linting, and local DevOps containers, see [Development Workflow & Tooling](#6.1).

```mermaid
graph TD
  classDef code fill:#fff,stroke:#333,stroke-width:2px;
  
  subgraph "Code Entity Space"
    UvSync["uv sync --all-packages"]:::code
    PnpmBuild["pnpm build (js/app)"]:::code
    ToxEnv["tox.ini (tox run -e unit_tests)"]:::code
    DekitRun["pnpm dev (dekit process manager)"]:::code
    HookScript[".codex/hooks/run_changed_file_checks.sh"]:::code
  end

  Developer["Developer Setup"] --> UvSync
  Developer --> PnpmBuild
  UvSync --> ToxEnv
  UvSync --> DekitRun
  PnpmBuild --> DekitRun
  HookScript --> UvSync

  title["Development Workflow Architecture"]
```
Sources: [DEVELOPMENT.md:36-58](), [.codex/hooks/run_changed_file_checks.sh:75-100](), [tox.ini:1-165]()

---

## 6.2. Testing Strategy

Phoenix employs a multi-tiered testing strategy spanning unit tests, integration tests against both SQLite and PostgreSQL backends, and end-to-end browser tests powered by Playwright [DEVELOPMENT.md:120-158](). Test execution is primarily orchestrated using `tox`, which runs isolated virtual environments for distinct packages (`arize-phoenix`, `phoenix-client`, `phoenix-evals`, `phoenix-otel`) [tox.ini:1-165](). Integration and canary tests validate database migrations, mock LLM servers, and client SDK contracts.

For details on writing and executing tests, configuring database fixtures, integration-docs testing, and running E2E suites, see [Testing Strategy](#6.2).

```mermaid
graph TD
  classDef code fill:#fff,stroke:#333,stroke-width:2px;

  subgraph "Code Entity Space"
    ToxIni["tox.ini (tox environments)"]:::code
    UnitTests["tests/unit/ (tox run -e unit_tests)"]:::code
    IntTests["tests/integration/ (tox run -e integration_tests)"]:::code
    PlaywrightCI[".github/workflows/playwright.yaml"]:::code
  end

  ToxIni --> UnitTests
  ToxIni --> IntTests
  PlaywrightCI --> PlaywrightRun["Playwright E2E Suite"]

  title["Testing Architecture Overview"]
```
Sources: [tox.ini:1-165](), [.github/workflows/playwright.yaml:1-132]()

---

## 6.3. CI/CD Pipeline

The continuous integration and deployment pipeline is driven by GitHub Actions, featuring conditional execution paths managed via path filters (`dorny/paths-filter`) to optimize build times [python-CI.yml:44-46](). Dedicated workflows handle Python matrix testing across multiple versions [python-CI.yml:114-184](), TypeScript type-checking and linting [typescript-CI.yml:41-101](), Playwright UI tests [playwright.yaml:44-136](), and automated cost-model synchronization [cost-sync.yml:1-89]().

For details on workflow triggers, quality gates, Docker build pipelines, and Claude-driven automation workflows, see [CI/CD Pipeline](#6.3).

```mermaid
graph TD
  classDef code fill:#fff,stroke:#333,stroke-width:2px;

  subgraph "Code Entity Space"
    PythonWorkflow[".github/workflows/python-CI.yml"]:::code
    TSWorkflow[".github/workflows/typescript-CI.yml"]:::code
    PlaywrightWorkflow[".github/workflows/playwright.yaml"]:::code
    CostSyncWorkflow[".github/workflows/cost-sync.yml"]:::code
  end

  Trigger["Push / PR Event"] --> PythonWorkflow
  Trigger --> TSWorkflow
  Trigger --> PlaywrightWorkflow
  Trigger --> CostSyncWorkflow

  title["CI/CD Workflow Pipeline"]
```
Sources: [.github/workflows/python-CI.yml:1-210](), [.github/workflows/typescript-CI.yml:1-91](), [.github/workflows/playwright.yaml:1-132](), [.github/workflows/cost-sync.yml:1-89]()

---

## 6.4. Release Management

Release management is automated using `release-please` configuration files, enforcing PEP 440-compliant semantic versioning across Python and TypeScript packages. The release pipeline generates changelogs, publishes production packages to PyPI and npm, and cuts pre-release development builds tied to specific commit SHAs [publish.yaml:18-22](). Container images are built for multiple architectures and pushed to registries alongside automatic manifest updates.

For release strategies, versioning schemes, changesets, and package publishing workflows, see [Release Management](#6.4).

Sources: [.github/workflows/publish.yaml:1-178](), [.github/workflows/release.yml:1-24]()

---

## 6.5. Kubernetes Deployment

Phoenix provides multi-stage `Dockerfile` definitions that bundle distroless Python container images with pre-compiled web assets and sandbox runtimes [Dockerfile:32-148](). Self-hosting is supported via Helm charts (`helm/`) and Kustomize manifests (`kustomize/`), enabling customizable deployments with PostgreSQL or SQLite persistence, secure ingress controllers, and built-in Prometheus metrics scraping [helm/values.yaml]().

For configuration parameters, authentication setups, database strategies, and Helm chart installation instructions, see [Kubernetes Deployment](#6.5).

```mermaid
graph TD
  classDef code fill:#fff,stroke:#333,stroke-width:2px;

  subgraph "Code Entity Space"
    Dockerfile["Dockerfile (Multi-stage build)"]:::code
    HelmValues["helm/values.yaml"]:::code
    KustomizeBase["kustomize/base/phoenix.yaml"]:::code
  end

  Dockerfile --> ContainerImage["Distroless Phoenix Image"]
  HelmValues --> HelmChart["Helm Deployment Chart"]
  KustomizeBase --> KustomizeDeploy["Kustomize Manifests"]

  title["Deployment Artifact Architecture"]
```
Sources: [Dockerfile:1-148](), [helm/values.yaml](), [kustomize/base/phoenix.yaml:1-41]()

---

## 6.6. API Reference Documentation

Phoenix documentation is built using Sphinx with autodoc extensions to extract docstrings from core Python modules, hosting generated outputs on ReadTheDocs. Additionally, a Mintlify documentation site driven by `docs.json` configuration provides user guides, SDK references, sitemap generation, and structured API reference documentation.

For instructions on updating docstrings, regenerating API references, managing Mintlify docs, and previewing documentation locally, see [API Reference Documentation](#6.6).

Sources: [.gitignore:85-87](), [DEVELOPMENT.md:150-176]()

---

## 6.7. Agent Skills & Plugin Distribution

The repository packages reusable AI agent capabilities under `.agents/skills` and distributes verified plugins for Claude and Codex environments via the `plugins/` directory. These configurations are tracked using `skills-lock.json` and tested against harness environments such as Harbor (`evals/harbor/`) to ensure reliable tool-calling and API interactions.

For details on creating custom skills, managing locks, configuring `.claude/.cursor/.codex` rules, and testing plugin integrations, see [Agent Skills & Plugin Distribution](#6.7).

```mermaid
graph TD
  classDef code fill:#fff,stroke:#333,stroke-width:2px;

  subgraph "Code Entity Space"
    AgentSkills[".agents/skills/ Library"]:::code
    PluginsDir["plugins/ Directory"]:::code
    HarborEval["evals/harbor/ Framework"]:::code
  end

  AgentSkills --> PluginsDir
  PluginsDir --> HarborEval

  title["Agent Skills and Plugin Ecosystem"]
```
Sources: [.gitignore:113-116](), [.codex/config.toml:1-2](), [evals/harbor/README.md:1-22]()

---

## 6.8. Factory: Agentic PR Automation

The `factory/` directory houses the agent-driven dispatch, review, log-scan, and finish pipelines that automate software engineering tasks within the repository. Operating in tandem with GitHub Actions workflows, agent role definitions (such as bug-fixer, feature-builder, and pr-reviewer) rely on established rubrics and vaults configurations to inspect code changes, enforce contribution standards [CONTRIBUTING.md:1-112](), and execute validation checks.

For detailed information on configuring agent roles, review pipelines, log-scan scripts, and vaults, see [Factory: Agentic PR Automation](#6.8).

```mermaid
graph TD
  classDef code fill:#fff,stroke:#333,stroke-width:2px;

  subgraph "Code Entity Space"
    HookScript[".codex/hooks/run_changed_file_checks.sh"]:::code
    ContributingGuide["CONTRIBUTING.md"]:::code
    ExtensionsJson[".vscode/extensions.json"]:::code
  end

  FactoryDispatch["Agent Dispatch Pipeline"] --> HookScript
  FactoryDispatch --> ContributingGuide
  ExtensionsJson --> DevEnvironment["Development Tooling"]

  title["Agentic Automation and Hook Architecture"]
```
Sources: [.codex/hooks/run_changed_file_checks.sh:1-100](), [CONTRIBUTING.md:1-112](), [.vscode/extensions.json:1-24]()

---

