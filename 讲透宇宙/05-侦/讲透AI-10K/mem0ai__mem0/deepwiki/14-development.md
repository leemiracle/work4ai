<!-- source: DeepWiki mcp.deepwiki.com · repo mem0ai/mem0 · page 14 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [SECURITY.md](SECURITY.md)
- [docs/components/vectordbs/overview.mdx](docs/components/vectordbs/overview.mdx)
- [docs/contributing/development.mdx](docs/contributing/development.mdx)
- [docs/contributing/documentation.mdx](docs/contributing/documentation.mdx)
- [docs/cookbooks/frameworks/gemini-3-with-mem0-mcp.mdx](docs/cookbooks/frameworks/gemini-3-with-mem0-mcp.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/integrations/crewai.mdx](docs/integrations/crewai.mdx)
- [docs/integrations/langchain-tools.mdx](docs/integrations/langchain-tools.mdx)
- [docs/platform/mem0-mcp.mdx](docs/platform/mem0-mcp.mdx)
- [mem0/utils/factory.py](mem0/utils/factory.py)
- [mem0/vector_stores/configs.py](mem0/vector_stores/configs.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This parent documentation page covers the developer workflow, setup instructions, testing framework, CI/CD pipeline, repository governance, documentation system, and AI coding assistant skills for the Mem0 codebase. As a polyglot monorepo containing Python and TypeScript SDKs, CLI tools, server components, and integrations, Mem0 relies on standardized tooling and automated checks to ensure code quality and seamless contributions.

For detailed instructions and deep dives into each sub-topic, refer to the respective child pages linked below.

Sources: [CONTRIBUTING.md:7-14](), [AGENTS.md:8-15]()

---

## Development Setup

The local development environment requires specific package managers depending on the target package. For Python components (`mem0/`), `hatch` is used for environment isolation and dependency resolution [AGENTS.md:75-76](). For TypeScript components (`mem0-ts/`), `pnpm` is strictly required [AGENTS.md:17-18](). 

Developers must install pre-commit hooks (`pre-commit install`) to ensure style checks via `ruff` and `isort` run automatically on every commit [AGENTS.md:76](). 

For details, see [Development Setup](#14.1).

```mermaid
graph TB
    PySetup["PythonEnvironmentSetup"]
    PreCommit["PreCommitHooks"]
    TsSetup["TypeScriptSetup"]
    
    PySetup --> PreCommit
    TsSetup --> PreCommit
```
Sources: [AGENTS.md:75-79](), [docs/contributing/development.mdx:111-135]()

---

## Testing

Mem0 employs specialized test frameworks for each language ecosystem. Python packages use `pytest` configured via `pyproject.toml`, while TypeScript packages rely on `jest` and `vitest` [AGENTS.md:28-32](). Developers run targeted test suites using make targets or package manager scripts before submitting contributions.

For details, see [Testing](#14.2).

```mermaid
graph LR
    PyTest["PythonSDK"]
    TsTest["TypeScriptSDK"]
    CliTest["CLIModules"]
    
    PyTest --> CI[GitHubActionsCI]
    TsTest --> CI
    CliTest --> CI
```
Sources: [AGENTS.md:28-32](), [Makefile:42-52]()

---

## CI/CD Pipeline

Continuous integration and deployment are handled through GitHub Actions workflows located in `.github/workflows/` [AGENTS.md:37](). The pipeline enforces pull request gates, path-based test filtering, and per-package CD releases triggered by version tag prefixes [.github/workflows/cd.yml:23]().

For details, see [CI/CD Pipeline](#14.3).

```mermaid
graph LR
    PR["PullRequest"] --> Gate["PRGateAndVouchCheck"]
    Gate --> CI["CITestMatrix"]
    CI --> Merge["MergeToMain"]
    Merge --> CD["CDReleaseWorkflows"]
```
Sources: [.github/workflows/pr-gate.yml:1-10](), [.github/workflows/ci.yml:1-20](), [.github/workflows/cd.yml:1-30]()

---

## Contributing and Repository Governance

Contributing to Mem0 follows an issue-first workflow where pull requests must link an accepted issue using `Closes #<number>` [CONTRIBUTING.md:37-40](). Contributors must also sign the Contributor License Agreement (CLA) [CONTRIBUTING.md:93-101]() and adhere to the project's Code of Conduct. Security vulnerabilities are handled privately via structured reporting channels [SECURITY.md:6-20]().

For details, see [Contributing and Repository Governance](#14.4).

```mermaid
graph TB
    Issue["OpenIssueAndGetAcceptedLabel"] --> PR["OpenPullRequest"]
    PR --> GateCheck["PRGateEvaluation"]
    GateCheck --> CLA["CLACheck"]
    CLA --> Review["CodeReviewAndVouchCheck"]
    Review --> Merge["Merge"]
```
Sources: [CONTRIBUTING.md:18-101](), [.github/workflows/pr-gate.yml:22-85](), [SECURITY.md:6-20]()

---

## Documentation System

Mem0’s documentation is built using Mintlify and hosted at `docs/` [AGENTS.md:35](). Local previewing requires Node.js and the Mintlify CLI (`mintlify dev`), which spins up a live documentation server [docs/contributing/documentation.mdx:11-41](). Changes to Mintlify configuration and `.mdx` pages are validated via automated link and coverage checks.

For details, see [Documentation System](#14.5).

```mermaid
graph LR
    Edit["EditMdxFilesInDocs"] --> Local["PreviewWithMintlifyDev"]
    Local --> Sync["RunLlmsTxtCoverageCheck"]
    Sync --> Commit["CommitChanges"]
```
Sources: [docs/contributing/documentation.mdx:15-41](), [AGENTS.md:53]()

---

## Skills for AI Coding Assistants

The repository features dedicated agent skill definitions inside the `skills/` directory [AGENTS.md:36](). These markdown-based reference and pipeline skills guide AI coding assistants through integration workflows, platform migrations, and testing routines.

For details, see [Skills for AI Coding Assistants](#14.6).

```mermaid
graph LR
    Ref["ReferenceSkills"] --> Assistant["AICodingAssistant"]
    Pipe["PipelineSkills"] --> Assistant
```
Sources: [AGENTS.md:36](), [AGENTS.md:49]()

---

