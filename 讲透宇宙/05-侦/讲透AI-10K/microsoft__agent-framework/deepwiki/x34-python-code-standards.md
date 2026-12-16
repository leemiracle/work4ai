<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page Python Code Standards · fetched 2026-11-19 -->

# Python Code Standards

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
- [python/CHANGELOG.md](python/CHANGELOG.md)
- [python/CODING_STANDARD.md](python/CODING_STANDARD.md)
- [python/packages/a2a/pyproject.toml](python/packages/a2a/pyproject.toml)
- [python/packages/ag-ui/pyproject.toml](python/packages/ag-ui/pyproject.toml)
- [python/packages/anthropic/pyproject.toml](python/packages/anthropic/pyproject.toml)
- [python/packages/copilotstudio/pyproject.toml](python/packages/copilotstudio/pyproject.toml)
- [python/packages/core/pyproject.toml](python/packages/core/pyproject.toml)
- [python/packages/devui/frontend/src/lib/utils.ts](python/packages/devui/frontend/src/lib/utils.ts)
- [python/packages/devui/pyproject.toml](python/packages/devui/pyproject.toml)
- [python/packages/lab/pyproject.toml](python/packages/lab/pyproject.toml)
- [python/packages/mem0/pyproject.toml](python/packages/mem0/pyproject.toml)
- [python/packages/purview/pyproject.toml](python/packages/purview/pyproject.toml)
- [python/packages/redis/pyproject.toml](python/packages/redis/pyproject.toml)
- [python/pyproject.toml](python/pyproject.toml)
- [python/samples/SAMPLE_GUIDELINES.md](python/samples/SAMPLE_GUIDELINES.md)
- [python/scripts/run_tasks_in_changed_packages.py](python/scripts/run_tasks_in_changed_packages.py)
- [python/scripts/tests/test_run_tasks_in_changed_packages.py](python/scripts/tests/test_run_tasks_in_changed_packages.py)
- [python/uv.lock](python/uv.lock)

</details>



## Purpose and Scope

The Python implementation of the Microsoft Agent Framework enforces rigorous code quality through automated tooling integrated into both local developer workflows and CI/CD pipelines. The framework utilizes modern Python development tools centered around **ruff** for high-speed linting and formatting, **pyright** and **mypy** for static type safety across source packages and test suites, and **uv** for high-performance dependency resolution and monorepo workspace management. All code quality checks and task execution routines are orchestrated via **poe** (`poethepoet`) task definitions embedded in package configuration files [python/pyproject.toml:31-44](), [python/packages/core/pyproject.toml:133-148](). Note that starting from release 1.25.0, the framework targets Python 3.11 or later [python/CHANGELOG.md:16-16]().

Sources: [python/pyproject.toml:31-44](), [python/packages/core/pyproject.toml:133-148](), [python/CHANGELOG.md:16-16]()

## Code Quality Tool Stack

The Python codebase relies on a curated set of development and validation utilities declared in workspace configuration files and executed via task runners [python/pyproject.toml:31-50](), [python/packages/core/pyproject.toml:110-148]().

| Tool | Purpose | Configuration Target |
|------|---------|----------------------|
| **ruff** | Fast linting, code formatting, and import sorting | `[tool.ruff]` [python/pyproject.toml:124-189]() |
| **pyright** | Static type checking for source packages | `[tool.pyright]` [python/packages/core/pyproject.toml:110-112]() |
| **mypy** | Strict type checking covering source and tests | `[tool.mypy]` [python/packages/core/pyproject.toml:114-128]() |
| **pytest** | Unit and integration test runner with coverage | `[tool.pytest.ini_options]` [python/pyproject.toml:191-195]() |
| **bandit** | Security vulnerability and static security checks | `[tool.bandit]` [python/packages/core/pyproject.toml:129-132]() |
| **poe** | Task orchestration and automation commands | `[tool.poe]` [python/packages/core/pyproject.toml:133-136]() |

Sources: [python/pyproject.toml:124-195](), [python/packages/core/pyproject.toml:110-136]()

### Code Quality Pipeline Architecture

The following diagram outlines the execution flow from local development tools to automated CI quality gates.

Title: Python Quality Gates Data Flow
```mermaid
graph TB
    subgraph LocalDevelopment["Local_Development_uv_poe"]
        VSCode["VSCode"] -->|"on_save"| RuffFmt["Ruff_Fmt"]
        VSCode -->|"editor_lsp"| PyrightLSP["Pyright_LSP"]
        PoeTasks["PoeTasks"] -->|"poe_lint"| RuffCheck["Ruff_Check"]
        PoeTasks -->|"poe_mypy"| MypyStrict["Mypy_Strict"]
        PoeTasks -->|"poe_test"| PytestCov["Pytest_Cov"]
    end
    
    subgraph CIWorkflow["CI_Quality_Gates"]
        GitHubActions["GitHub_Actions"] -->|"python-code-quality.yml"| LintJob["Lint_Job"]
        GitHubActions -->|"python-test-coverage.yml"| TestJob["Test_Job"]
    end
    
    LintJob --> RuffCheck
    LintJob --> PyrightVerify["Pyright_Verify"]
    LintJob --> MypyStrict
    TestJob --> PytestCov
    PytestCov -->|"coverage_threshold"| CoverageReport["Coverage_Report"]
```

Sources: [python/pyproject.toml:124-195](), [python/packages/core/pyproject.toml:133-148]()

## Coding Standards and Conventions

The framework mandates strict conventions across all packages in the monorepo workspace to guarantee uniform code readability and maintainability [python/pyproject.toml:124-190]().

### Formatting and Linting
*   **Line Length**: Capped at 120 characters across all python files [python/pyproject.toml:125-125]().
*   **Target Python Version**: Optimized and validated for Python 3.11 and higher [python/pyproject.toml:125-126](), [python/CHANGELOG.md:16-16]().
*   **Selected Ruff Linters**: Enables checks including async rules (`ASYNC`), bugbear checks (`B`), copyright notices (`CPY`), docstring conventions (`D`), pycodestyle errors and warnings (`E`, `W`), flake8-quotes (`Q`), return annotations (`RET`), and specific framework rules (`RUF`) [python/pyproject.toml:138-160]().
*   **Docstring Convention**: Google-style docstrings are enforced for public interfaces [python/pyproject.toml:184-185]().
*   **Copyright Header**: Every source file must begin with the exact Microsoft copyright header notice [python/pyproject.toml:187-189]().

Sources: [python/pyproject.toml:124-190](), [python/CHANGELOG.md:16-16]()

### Type Annotation Policy
Type annotations are enforced rigorously on core public APIs while permitting pragmatic typing inside test code and internal helpers [python/packages/core/pyproject.toml:114-128]().
*   **Strict Type Checking**: Core packages run `mypy` in strict mode with Pydantic plugin integration [python/packages/core/pyproject.toml:114-116]().
*   **Type Ignore Directives**: Use `# pyright: ignore[...]` with explicit error codes when type violations are unavoidable in source files; avoid broad `# type: ignore` suppressions [python/packages/core/pyproject.toml:124-124]().
*   **Generic TypeVars**: Suffix generic type variables with `T` (e.g., `ChatResponseT`) [python/packages/core/pyproject.toml:114-128]().

Sources: [python/packages/core/pyproject.toml:114-128]()

## Association: Type Entities

Title: Natural Language to Code Entity Space - Typing
```mermaid
graph TD
    subgraph NaturalLanguage["Natural_Language_Space"]
        SourceTypeIntegrity["Source_Type_Integrity"]
        TestTypeValidation["Test_Type_Validation"]
        DependencyResolution["Dependency_Resolution"]
        TaskAutomation["Task_Automation"]
    end

    subgraph CodeSpace["Code_Entity_Space"]
        toolPyright["tool.pyright"]
        toolMypy["tool.mypy"]
        toolUv["tool.uv"]
        toolPoe["tool.poe"]
    end

    SourceTypeIntegrity --- toolPyright
    TestTypeValidation --- toolMypy
    DependencyResolution --- toolUv
    TaskAutomation --- toolPoe

    toolPoe -.triggers.-> toolPyright
    toolPoe -.triggers.-> toolMypy
    toolUv -.manages.-> toolPyright
```

Sources: [python/pyproject.toml:58-73](), [python/packages/core/pyproject.toml:110-148]()

## Code Coverage Enforcement

The testing infrastructure guarantees that code modifications do not regress reliability metrics across agent runtimes and client integrations [python/packages/core/pyproject.toml:145-147]().

### Coverage Execution and Reporting
*   **Measurement Tool**: `pytest-cov` is configured in package test suites to record line and branch execution coverage [python/pyproject.toml:34-34](), [python/packages/core/pyproject.toml:147-147]().
*   **Omitted Paths**: Initialization modules (`**/__init__.py`) are excluded from coverage calculations to prevent distortion of functional metrics [python/packages/core/pyproject.toml:109-112]().
*   **Execution Commands**: Poe task automation exposes command shortcuts such as `poe test` which automatically applies coverage reporting filters like `--cov-report=term-missing:skip-covered` [python/packages/core/pyproject.toml:145-147]().

Sources: [python/pyproject.toml:34-34](), [python/packages/core/pyproject.toml:109-112](), [python/packages/core/pyproject.toml:145-147]()

## Package Management and Build System

The Python workspace utilizes a modern monorepo layout managed by `uv` workspaces [python/pyproject.toml:74-76]() alongside specialized build backends per sub-package [python/packages/core/pyproject.toml:159-161](), [python/packages/ag-ui/pyproject.toml:51-53]().

### Build Backends and Distribution
*   **Build Systems**: Packages employ modern PEP 517 build backends such as `flit_core.buildapi` [python/packages/core/pyproject.toml:159-161]() and `hatchling.build` [python/packages/ag-ui/pyproject.toml:51-53]().
*   **Workspace Member Configuration**: Sub-packages are organized under `packages/*` and resolved as editable dependencies during local development [python/pyproject.toml:74-81]().

Sources: [python/pyproject.toml:74-81](), [python/packages/core/pyproject.toml:159-161](), [python/packages/ag-ui/pyproject.toml:51-53]()

## Association: Workspace Structure

Title: Natural Language to Code Entity Space - Workspace
```mermaid
graph TD
    subgraph NaturalLanguage["Natural_Language_Space"]
        MonorepoRoot["Monorepo_Root"]
        CoreLogic["Core_Logic"]
        ExperimentalLab["Experimental_Lab"]
        UIIntegration["UI_Integration"]
    end

    subgraph CodeSpace["Code_Entity_Space"]
        pythonPyproject["python/pyproject.toml"]
        packagesCore["packages/core"]
        packagesLab["packages/lab"]
        packagesAgUi["packages/ag-ui"]
    end

    MonorepoRoot --- pythonPyproject
    CoreLogic --- packagesCore
    ExperimentalLab --- packagesLab
    UIIntegration --- packagesAgUi

    pythonPyproject -.defines_workspace.-> packagesCore
    pythonPyproject -.defines_workspace.-> packagesLab
    pythonPyproject -.defines_workspace.-> packagesAgUi
```

Sources: [python/pyproject.toml:74-123](), [python/packages/core/pyproject.toml:1-33](), [python/packages/lab/pyproject.toml:1-24](), [python/packages/ag-ui/pyproject.toml:1-32]()

---

