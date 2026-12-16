<!-- source: DeepWiki mcp.deepwiki.com · repo apify/crawlee-python · page 9 Development Workflow · fetched 2026-11-17 -->

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.rules.md](.rules.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/guides/code_examples/stagehand_crawler/basic_example.py](docs/guides/code_examples/stagehand_crawler/basic_example.py)
- [docs/guides/code_examples/stagehand_crawler/browserbase_example.py](docs/guides/code_examples/stagehand_crawler/browserbase_example.py)
- [docs/guides/stagehand_crawler.mdx](docs/guides/stagehand_crawler.mdx)

</details>



## Purpose and Scope

This document provides an overview of the development workflow for contributing to Crawlee Python. It covers the development environment setup, toolchain, task automation, and the development cycle from local changes to code quality verification.

For specific details on:
- Setting up the local environment and managing dependencies, see [Local Setup and Dependencies](#9.1)
- Code quality enforcement tools and standards, see [Code Quality Tools](#9.2)
- Testing infrastructure and test execution, see [Testing Infrastructure](#9.3)
- Continuous integration and automated checks, see [CI/CD Pipeline](#11)

## Development Environment Overview

Crawlee Python uses a modern Python development stack centered around `uv` for fast dependency management and `poe` (Poe the Poet) as a task runner. The development workflow emphasizes automation and code quality through integrated linting, type checking, and testing tools.

### Core Development Tools

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **uv** | Fast Python package and project manager | [pyproject.toml]() |
| **poe** | Task runner for development commands | [pyproject.toml:tool.poe.tasks]() |
| **ruff** | Linting and code formatting | [pyproject.toml:tool.ruff]() |
| **ty** | Type checking | [pyproject.toml:tool.ty]() |
| **pytest** | Testing framework | [pyproject.toml:tool.pytest]() |
| **pre-commit** | Git hook automation | [.pre-commit-config.yaml:1-14]() |

Sources: [CONTRIBUTING.md:1-126]()

### Development Environment Architecture

```mermaid
graph TB
    Dev["Developer"]

    subgraph "Package Management"
        UV["uv<br/>Package manager"]
        PyProject["pyproject.toml<br/>Dependencies & config"]
        VEnv[".venv<br/>Virtual environment"]
    end

    subgraph "Task Automation"
        Poe["poe (Poe the Poet)<br/>Task runner"]
        Tasks["[tool.poe.tasks]<br/>Task definitions"]
    end

    subgraph "Code Quality Pipeline"
        PreCommit[".pre-commit-config.yaml<br/>Git hooks"]
        Ruff["ruff<br/>Lint & format"]
        Ty["ty<br/>Type check"]
        Pytest["pytest<br/>Unit tests"]
    end

    subgraph "Source Code"
        SrcFiles["src/crawlee/**/*.py"]
        TestFiles["tests/**/*.py"]
        DocsFiles["docs/**/*.md"]
    end

    Dev --> UV
    UV --> PyProject
    UV --> VEnv
    UV --> Poe
    Poe --> Tasks

    Tasks --> Ruff
    Tasks --> Ty
    Tasks --> Pytest

    Dev --> PreCommit
    PreCommit --> Ruff
    PreCommit --> Ty

    Ruff --> SrcFiles
    Ty --> SrcFiles
    Pytest --> SrcFiles
    Pytest --> TestFiles

    style UV fill:#f9f9f9
    style Poe fill:#f9f9f9
    style PreCommit fill:#f9f9f9
```

Sources: [CONTRIBUTING.md:9-12](), [.pre-commit-config.yaml:1-14]()

## Development Cycle

The typical development workflow follows a cycle of code changes, local validation, and automated verification. The workflow integrates multiple quality gates to ensure code meets project standards before reaching the repository.

### Standard Development Flow

```mermaid
graph TB
    Start["Start Development"]

    subgraph "Initial Setup"
        Clone["git clone repository"]
        Install["uv run poe install-dev"]
        Setup["IDE configuration"]
    end

    subgraph "Development Loop"
        Code["Write/modify code"]
        LocalCheck["Local validation"]

        subgraph "Code Quality Checks"
            Format["uv run poe format"]
            Lint["uv run poe lint"]
            Type["uv run poe type-check"]
            Test["uv run poe unit-tests"]
        end

        AllChecks["uv run poe check-code<br/>(runs all checks)"]
    end

    subgraph "Git Operations"
        GitAdd["git add"]
        PreCommitHooks["pre-commit hooks<br/>lint-check & type-check"]
        Commit["git commit"]
        Push["git push"]
    end

    subgraph "CI Pipeline"
        PRChecks["GitHub Actions<br/>PR checks"]
        Review["Code review"]
        Merge["Merge to master"]
    end

    Start --> Clone
    Clone --> Install
    Install --> Setup
    Setup --> Code

    Code --> LocalCheck
    LocalCheck --> Format
    LocalCheck --> Lint
    LocalCheck --> Type
    LocalCheck --> Test

    Format --> AllChecks
    Lint --> AllChecks
    Type --> AllChecks
    Test --> AllChecks

    AllChecks --> GitAdd
    GitAdd --> PreCommitHooks
    PreCommitHooks --> Commit
    Commit --> Push

    Push --> PRChecks
    PRChecks --> Review
    Review --> Merge

    Merge -.-> Code
```

Sources: [CONTRIBUTING.md:33-91](), [.pre-commit-config.yaml:1-14]()

## Task Runner Commands

Crawlee uses Poe the Poet as a task runner, with all tasks defined in `pyproject.toml` under `[tool.poe.tasks]`. Tasks can be executed with `uv run poe <task>`.

### Available Development Tasks

| Task Command | Description | Usage Scenario |
|--------------|-------------|----------------|
| `install-dev` | Install development dependencies | Initial setup, dependency updates |
| `check-code` | Run lint, type-check, and unit-tests | Pre-commit verification |
| `lint` | Run ruff linter | Check code style issues |
| `format` | Fix lint issues and format code | Automated code formatting |
| `type-check` | Run ty type checker | Verify type annotations |
| `unit-tests` | Run pytest unit tests | Validate functionality |
| `unit-tests-cov` | Run unit tests with coverage report | Coverage analysis |
| `e2e-templates-tests` | Run end-to-end template tests | Template validation |
| `build-docs` | Build Docusaurus documentation | Documentation generation |
| `run-docs` | Run documentation locally | Documentation preview |
| `build` | Build distribution package | Package creation |
| `clean` | Remove build artifacts and caches | Cleanup |

Sources: [CONTRIBUTING.md:14-29]()

### Task Execution Flow

```mermaid
graph LR
    subgraph "Developer Commands"
        DevCmd["uv run poe <task>"]
    end

    subgraph "Task Definitions"
        PyProject["pyproject.toml<br/>[tool.poe.tasks]"]
    end

    subgraph "Composite Tasks"
        CheckCode["check-code<br/>= lint + type-check + unit-tests"]
    end

    subgraph "Individual Tasks"
        Lint["lint<br/>ruff check"]
        Format["format<br/>ruff check --fix<br/>ruff format"]
        TypeCheck["type-check<br/>ty check"]
        UnitTests["unit-tests<br/>pytest"]
        UnitTestsCov["unit-tests-cov<br/>pytest --cov"]
    end

    DevCmd --> PyProject
    PyProject --> CheckCode
    PyProject --> Lint
    PyProject --> Format
    PyProject --> TypeCheck
    PyProject --> UnitTests
    PyProject --> UnitTestsCov

    CheckCode --> Lint
    CheckCode --> TypeCheck
    CheckCode --> UnitTests
```

Sources: [CONTRIBUTING.md:14-29](), [CONTRIBUTING.md:42-91]()

## Pre-Commit Hooks

Pre-commit hooks automatically run code quality checks before each commit, ensuring that only validated code enters the repository. The hooks are configured in `.pre-commit-config.yaml`.

### Hook Configuration

The pre-commit configuration defines two hooks that run locally:

| Hook ID | Name | Command | Purpose |
|---------|------|---------|---------|
| `lint-check` | Lint check | `uv run poe lint` | Verify code style compliance |
| `type-check` | Type check | `uv run poe type-check` | Verify type annotations |

Both hooks use `pass_filenames: false`, meaning they check the entire codebase rather than individual files.

```mermaid
graph LR
    subgraph "Git Commit Flow"
        GitCommit["git commit"]
    end

    subgraph "Pre-Commit Framework"
        PCConfig[".pre-commit-config.yaml<br/>repos.local.hooks"]
        Hook1["lint-check<br/>entry: uv run poe lint"]
        Hook2["type-check<br/>entry: uv run poe type-check"]
    end

    subgraph "Tool Execution"
        RuffCheck["ruff check<br/>Scan all files"]
        TyCheck["ty check<br/>Verify types"]
    end

    subgraph "Outcomes"
        Pass["✓ Commit succeeds"]
        Fail["✗ Commit blocked<br/>Fix issues and retry"]
    end

    GitCommit --> PCConfig
    PCConfig --> Hook1
    PCConfig --> Hook2

    Hook1 --> RuffCheck
    Hook2 --> TyCheck

    RuffCheck --> Pass
    RuffCheck --> Fail
    TyCheck --> Pass
    TyCheck --> Fail
```

Sources: [.pre-commit-config.yaml:1-14]()

## Commit Convention

Crawlee follows the [Conventional Commits](https://www.conventionalcommits.org/) specification. This convention is used by automated tooling to determine version bumps during the release process.

### Commit Types

| Type | Purpose | Version Impact |
|------|---------|----------------|
| `feat` | New feature | Minor version bump |
| `fix` | Bug fix | Patch version bump |
| `docs` | Documentation only | No version bump |
| `style` | Code style changes | No version bump |
| `refactor` | Code refactoring | No version bump |
| `perf` | Performance improvement | Patch version bump |
| `test` | Test changes | No version bump |
| `build` | Build system changes | No version bump |
| `ci` | CI configuration changes | No version bump |
| `chore` | Other maintenance | No version bump |
| `revert` | Revert previous commit | Depends on reverted commit |

Breaking changes can be indicated by adding `!` after the type (e.g., `feat!:`) or by including `BREAKING CHANGE:` in the commit body, resulting in a major version bump.

Sources: [CONTRIBUTING.md:118-137]()

## File Organization and Ignored Paths

The `.gitignore` file defines patterns for files and directories that should not be tracked in version control.

### Ignored Categories

| Category | Patterns | Purpose |
|----------|----------|---------|
| **AI Tools** | `.agent`, `.cursor`, `.copilot`, etc. | AI assistant configuration |
| **Caches** | `__pycache__`, `.pytest_cache`, `.ruff_cache`, `.ty_cache` | Build and tool caches |
| **Virtual Environments** | `.venv`, `.env`, `.python-version` | Python environments |
| **Build Artifacts** | `*.egg-info/`, `dist/`, `build/` | Package distribution files |
| **Coverage Reports** | `.coverage*`, `htmlcov/`, `coverage-*.xml` | Test coverage data |
| **IDE Files** | `.idea`, `.vscode`, `.DS_Store` | Editor configuration |
| **Documentation** | `website/build`, `website/node_modules`, `docs/changelog.md` | Generated documentation |
| **Storage** | `storage/` | Default storage directory |
| **Temporary** | `tmp/` | Temporary files |

Sources: [.gitignore:1-88]()

## Documentation Development

Documentation development follows a separate workflow focused on content authoring and website generation. See [Documentation System](#12) for comprehensive details.

Quick commands for documentation work:
- `uv run poe build-docs` - Build the complete documentation website
- `uv run poe run-docs` - Start local development server (requires Node.js 20+)

Documentation sources include:
- Python docstrings (Google format) extracted via pydoc-markdown
- Markdown files in `docs/` directory
- Generated API documentation rendered via Docusaurus

Sources: [CONTRIBUTING.md:106-116]()

## Release Workflow Overview

Releases are automated through GitHub Actions. While developers typically don't manually publish releases, understanding the release workflow is important for planning changes.

### Release Types

| Release Type | Trigger | Version Determination | Publication |
|--------------|---------|----------------------|-------------|
| **Beta Release** | Automatic on master merge | Conventional commits + beta suffix increment | PyPI |
| **Stable Release** | Manual workflow trigger | Conventional commits (auto) or custom version | PyPI + GitHub Release |

See [Release Automation](#11.2) for detailed information about the release pipeline.

Sources: [CONTRIBUTING.md:138-158]()

---

