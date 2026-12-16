<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · page 9 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/instructions/dotnet.instructions.md](.github/instructions/dotnet.instructions.md)
- [.github/instructions/python.instructions.md](.github/instructions/python.instructions.md)
- [.github/skills/pull-requests/SKILL.md](.github/skills/pull-requests/SKILL.md)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/assets/readme-banner.png](docs/assets/readme-banner.png)
- [dotnet/.github/skills/pull-requests/SKILL.md](dotnet/.github/skills/pull-requests/SKILL.md)
- [dotnet/.gitignore](dotnet/.gitignore)
- [dotnet/nuget/NUGET.md](dotnet/nuget/NUGET.md)
- [dotnet/nuget/icon.png](dotnet/nuget/icon.png)
- [python/.github/skills/pull-requests/SKILL.md](python/.github/skills/pull-requests/SKILL.md)
- [python/.github/skills/python-code-quality/SKILL.md](python/.github/skills/python-code-quality/SKILL.md)
- [python/.github/skills/python-development/SKILL.md](python/.github/skills/python-development/SKILL.md)
- [python/.github/skills/python-package-management/SKILL.md](python/.github/skills/python-package-management/SKILL.md)
- [python/.github/skills/python-testing/SKILL.md](python/.github/skills/python-testing/SKILL.md)
- [python/.pre-commit-config.yaml](python/.pre-commit-config.yaml)
- [python/AGENTS.md](python/AGENTS.md)
- [python/CODING_STANDARD.md](python/CODING_STANDARD.md)
- [python/packages/devui/frontend/src/lib/utils.ts](python/packages/devui/frontend/src/lib/utils.ts)
- [python/samples/SAMPLE_GUIDELINES.md](python/samples/SAMPLE_GUIDELINES.md)
- [python/scripts/run_tasks_in_changed_packages.py](python/scripts/run_tasks_in_changed_packages.py)
- [python/scripts/tests/test_run_tasks_in_changed_packages.py](python/scripts/tests/test_run_tasks_in_changed_packages.py)

</details>



This guide serves as an entry point for contributors and developers working on the Microsoft Agent Framework repository. It provides a high-level overview of local environment setup, testing procedures, GitHub Actions CI/CD pipelines, code quality enforcement, and contribution standards for both the Python and .NET implementations.

For deep technical instructions, see the child pages: [Building and Testing](#9.1), [CI/CD Infrastructure](#9.2), [Code Quality and Standards](#9.3), and [Contributing Guidelines](#9.4).

---

## Development Environment Overview

The repository maintains parallel implementations across Python and .NET, each utilizing specialized tooling configurations. Python workspace management relies on `uv` (`python/pyproject.toml`) and `poethepoet` task orchestration (`python/scripts/workspace_poe_tasks.py`), while .NET uses MSBuild solutions (`*.slnx`) and centralized package management (`dotnet/Directory.Packages.props`).

Title: "Development Stack Architecture"
```mermaid
graph TB
    subgraph PythonStack["Python Development Stack"]
        UV["uv"] --> UVLock["python/uv.lock"]
        UV --> RootPyProject["python/pyproject.toml"]
        RootPyProject --> Poe["poethepoet"]
        Poe --> Tasks["python/scripts/workspace_poe_tasks.py"]
    end
    
    subgraph DotNetStack[".NET Development Stack"]
        MSBuild["MSBuild / dotnet CLI"] --> GlobalJson["dotnet/global.json"]
        MSBuild --> DirPkgs["dotnet/Directory.Packages.props"]
        MSBuild --> SlnxFiles["*.slnx"]
    end
    
    subgraph SharedTools["Shared Tools"]
        Git["Git & GitHub"] --> GitHubActions[".github/workflows/"]
    end
```
Sources: [python/pyproject.toml:1-10](), [CONTRIBUTING.md:7-12]()

---

## Building and Testing

Instructions for building and testing the framework locally in both .NET and Python are detailed in [Building and Testing](#9.1).

Python development uses `uv` to manage monorepo packages, supporting Python versions 3.11 through 3.15, with test suites executed via `poethepoet` [python/.github/skills/python-package-management/SKILL.md:42-49](). .NET development targets multiple target frameworks such as `net8.0`, `net9.0`, and `net10.0`, utilizing solution files (`.slnx`) for building core components and sample verification tools.

For detailed setup commands, environment variables, and local validation workflows, see [Building and Testing](#9.1).

Sources: [python/.github/skills/python-package-management/SKILL.md:42-49](), [CONTRIBUTING.md:100-106]()

---

## CI/CD Infrastructure

An overview of the GitHub Actions-based CI/CD system, including validation pipelines, testing matrices, release automation, and repository automation bots, is available in [CI/CD Infrastructure](#9.2).

The framework uses path-based filtering (`dorny/paths-filter`) defined in workflow configurations to optimize runner utilization across language changes.

Title: "CI/CD Validation Pipeline"
```mermaid
graph LR
    PR["Pull Request"] --> Filter["dorny/paths-filter"]
    
    Filter -->|".NET changes"| NetCI[".github/workflows/dotnet-build-and-test.yml"]
    Filter -->|"Python changes"| PyCI[".github/workflows/python-merge-tests.yml"]
    
    NetCI --> NetBuild["dotnet build"]
    PyCI --> PyUnit["uv run poe test"]
    
    NetCI --> Gate["Quality Gate"]
    PyCI --> Gate
    
    Gate -->|"Success"| Merge["Merge to Main"]
```
Sources: [.github/workflows/dotnet-build-and-test.yml:1-30](), [.github/workflows/python-merge-tests.yml:1-30]()

For details on pipeline topologies, integration test services, and sample validation jobs, see [CI/CD Infrastructure](#9.2).

Sources: [.github/workflows/dotnet-build-and-test.yml:1-30](), [.github/workflows/python-merge-tests.yml:1-30]()

---

## Code Quality and Standards

Documentation regarding code quality standards and enforcement mechanisms for both languages can be found in [Code Quality and Standards](#9.3).

Both implementations enforce strict quality standards through automated linting, formatting, and type-checking pipelines. Python code adheres to standards defined in `python/CODING_STANDARD.md` and is validated via Ruff, Pyright, and pre-commit hooks [python/CODING_STANDARD.md:38-42](), [python/.pre-commit-config.yaml:50-55](). .NET projects enforce code standards via MSBuild warnings-as-errors (`--warnaserror`), static analyzers, and public API tracking.

For details on coverage thresholds, analyzers, and formatting tools, see [Code Quality and Standards](#9.3).

Sources: [python/CODING_STANDARD.md:38-42](), [python/.pre-commit-config.yaml:50-55]()

---

## Contributing Guidelines

Guidelines for contributing to the repository, including the pull request process, code review expectations, and testing requirements, are outlined in [Contributing Guidelines](#9.4).

Contributors must follow the repository's coding standards, maintain public API compatibility, and provide unit or integration tests for new features and bug fixes [CONTRIBUTING.md:100-110](). Automated PR validation workflows assist maintainers in evaluating contributions against required test suites and quality gates.

For detailed contribution steps, PR descriptions guidelines, and agent workflow guidance, see [Contributing Guidelines](#9.4).

Sources: [CONTRIBUTING.md:100-110]()

---

