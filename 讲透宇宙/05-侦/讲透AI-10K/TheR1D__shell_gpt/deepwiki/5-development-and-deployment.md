<!-- source: DeepWiki mcp.deepwiki.com · repo TheR1D/shell_gpt · page 5 Development and Deployment · fetched 2026-11-19 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [pyproject.toml](pyproject.toml)
- [scripts/format.sh](scripts/format.sh)
- [scripts/lint.sh](scripts/lint.sh)

</details>



This page provides an overview of development processes, testing methodologies, continuous integration, deployment pipelines, and contribution guidelines for Shell GPT. It documents how the codebase is maintained, tested, built, and released to users.

For more specific information on individual topics, see the subsections on [Testing](#5.1), [CI/CD Pipelines](#5.2), [Docker Support](#5.3), and [Contributing Guide](#5.4).

## Development Environment Setup and Quality Assurance

Setting up a development environment for Shell GPT involves installing the package in editable mode with development and testing extras. The project uses `hatchling` as the build backend [pyproject.toml:1-3](). Code formatting, linting, and type checking are strictly enforced via project scripts and static analysis tools defined in `pyproject.toml` [pyproject.toml:40-52]().

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        DevWorkflow["DevelopmentWorkflow"]
        Formatting["CodeFormatting"]
        LintingAndTyping["StaticAnalysisAndLinting"]
    end

    subgraph "CodeEntitySpace"
        PyProject["pyproject.toml"]
        FormatScript["scripts/format.sh"]
        LintScript["scripts/lint.sh"]
        RuffTool["ruff"]
        BlackTool["black"]
        IsortTool["isort"]
        MypyTool["mypy"]
        CodespellTool["codespell"]
    end

    DevWorkflow --> PyProject
    Formatting --> FormatScript
    FormatScript --> RuffTool
    FormatScript --> BlackTool
    FormatScript --> IsortTool
    FormatScript --> CodespellTool

    LintingAndTyping --> LintScript
    LintScript --> MypyTool
    LintScript --> RuffTool
    LintScript --> BlackTool
    LintScript --> IsortTool
    LintScript --> CodespellTool
```
*Figure 1: Mapping development workflows to code quality scripts and tools.*

Shell GPT is developed with strict typing requirements and employs several code quality tools defined in `pyproject.toml`:
- **Black**: Code formatter [pyproject.toml:44]()
- **isort**: Import sorter [pyproject.toml:43]()
- **ruff**: Fast Python linter [pyproject.toml:50]()
- **mypy**: Static type checker [pyproject.toml:45]()
- **codespell**: Spell checker for source code [pyproject.toml:47]()

To set up your development environment:
1. Create and activate a virtual environment.
2. Install dependencies including development and test requirements:
   ```bash
   pip install -e ".[dev,test]"
   ```

Sources:
- [pyproject.toml:1-52]()
- [scripts/format.sh:1-7]()
- [scripts/lint.sh:1-10]()

## Testing Framework

Testing is a critical aspect of Shell GPT development. The project uses `pytest` alongside specialized utilities, mocks for the completion boundary and printers, and comprehensive integration test suites.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        TestExecution["TestExecutionSuite"]
        TestConfig["TestConfiguration"]
    end

    subgraph "CodeEntitySpace"
        PyTest["pytest"]
        TestDeps["pyproject.toml[test]"]
        CodespellAction[".github/workflows/codespell.yml"]
    end

    TestExecution --> PyTest
    TestConfig --> TestDeps
    CodespellAction --> PyTest
```
*Figure 2: Mapping test specifications and spellchecking workflows to configuration and execution entities.*

### Key Testing Components:
- **Mocking**: Tests frequently mock the completion boundary and printer layers to avoid actual LLM network calls.
- **Test Runners**: Standard dependencies include `pytest` and `requests-mock` [pyproject.toml:40-42]().
- **CI Integration**: Tests are executed across a matrix of Python versions (3.10 to 3.13) in GitHub Actions.

For details, see [Testing](#5.1).

Sources:
- [pyproject.toml:40-48]()
- [.github/workflows/codespell.yml:1-22]()

## CI/CD Pipelines and Packaging

Shell GPT employs GitHub Actions for continuous integration and deployment, managing linting, testing, multi-architecture Docker image publishing, and automated PyPI releases with Sigstore signing.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        CIWorkflow["ContinuousIntegration"]
        ReleaseWorkflow["ReleaseAutomation"]
        SpellCheck["SpellCheckingWorkflow"]
    end

    subgraph "CodeEntitySpace"
        LintScript["scripts/lint.sh"]
        PyProject["pyproject.toml"]
        VersionFile["sgpt/__version__.py"]
        CodespellYml[".github/workflows/codespell.yml"]
    end

    CIWorkflow --> LintScript
    ReleaseWorkflow --> PyProject
    ReleaseWorkflow --> VersionFile
    SpellCheck --> CodespellYml
```
*Figure 3: Mapping CI/CD pipelines to underlying configuration and validation scripts.*

### Workflow Summary
- **Lint and Test**: Runs linting via `scripts/lint.sh` and test suites across supported Python environments.
- **Release**: Triggered by version changes in `sgpt/__version__.py` [pyproject.toml:62-63](), automating wheel builds via `hatchling` [pyproject.toml:1-3](), PyPI publishing, and Sigstore signing.
- **Docker**: Builds multi-arch container images for the GitHub Container Registry (GHCR).
- **Codespell**: Validates spelling across source files via dedicated workflows [.github/workflows/codespell.yml:1-22]().

For details, see [CI/CD Pipelines](#5.2).

Sources:
- [pyproject.toml:1-3, 62-63]()
- [.github/workflows/codespell.yml:1-22]()
- [scripts/lint.sh:1-10]()

## Docker Support

Shell GPT provides containerized execution configurations via a dedicated `Dockerfile` and devcontainer setups. This isolates the runtime environment, manages python dependencies cleanly, and ensures consistent shell behavior across platforms.

The Docker setup includes:
- **Base Image**: Lightweight Python container images.
- **Volume Persistence**: A designated volume at `/tmp/shell_gpt` for caching and configuration storage.
- **Entrypoint**: Configured to execute the `sgpt` command line interface directly via package entrypoints [pyproject.toml:54-55]().

For details, see [Docker Support](#5.3).

Sources:
- [pyproject.toml:54-55]()

## Contributing Guide

Contributing to Shell GPT requires adhering to code style, formatting, and linting guidelines. Automated scripts simplify enforcement.

### Code Quality Enforcement
- **`scripts/format.sh`**: Automatically formats code and fixes issues using `ruff --fix`, `black`, `isort`, and `codespell --write-changes` [scripts/format.sh:1-7]().
- **`scripts/lint.sh`**: Validates compliance with `mypy`, `ruff`, `black --check`, `isort --check-only`, and `codespell` [scripts/lint.sh:1-10]().

### Versioning and Metadata
The project version is single-sourced in `sgpt/__version__.py` [pyproject.toml:62-63](), which `hatchling` reads dynamically during builds.

For details, see [Contributing Guide](#5.4).

Sources:
- [pyproject.toml:62-63]()
- [scripts/format.sh:1-7]()
- [scripts/lint.sh:1-10]()

---

