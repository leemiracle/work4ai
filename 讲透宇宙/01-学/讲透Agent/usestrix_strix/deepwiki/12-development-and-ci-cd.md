<!-- source: DeepWiki mcp.deepwiki.com · repo usestrix/strix · page 12 Development and CI/CD · fetched 2026-11-13 -->

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [docs/contributing.mdx](docs/contributing.mdx)
- [docs/index.mdx](docs/index.mdx)
- [docs/llm-providers/anthropic.mdx](docs/llm-providers/anthropic.mdx)
- [docs/llm-providers/openrouter.mdx](docs/llm-providers/openrouter.mdx)
- [docs/llm-providers/overview.mdx](docs/llm-providers/overview.mdx)
- [docs/quickstart.mdx](docs/quickstart.mdx)

</details>



This parent wiki page provides a high-level overview of contributing, quality gates, packaging, and pipeline integration for Strix. Strix uses a modern Python development stack centered around **uv** for dependency management [CONTRIBUTING.md:12-12]() and Python 3.12+ [CONTRIBUTING.md:9-9](). 

For detailed technical guidance, see the child pages:
- [Development Environment Setup](#12.1) — uv-based setup, `Makefile` targets, pre-commit hooks, and contributor workflow.
- [Code Quality and Testing](#12.2) — Ruff, mypy, pyright, bandit configuration, pytest suite layout, and conftest fixtures.
- [Building and Packaging](#12.3) — Hatchling build hooks compiling the Go TUI, PyInstaller build, and release scripts.
- [CI/CD Integration](#12.4) — Using headless Strix in GitHub Actions and pipelines: secrets, exit code 2 semantics, and SARIF uploads.
- [Documentation and Repository Meta](#12.5) — `docs/` site structure, issue templates, and repository assets.

---

## Development Ecosystem and Tooling

The project configuration defines the core environment managed via `uv` [CONTRIBUTING.md:12-12]() and standard packaging tools [CONTRIBUTING.md:117-131]().

### Package Configuration Summary

| Configuration | Details | Source |
|--------------|---------|--------|
| **Python Version** | `>=3.12` | [CONTRIBUTING.md:9-9]() |
| **Dependency Manager** | `uv` | [CONTRIBUTING.md:12-12]() |
| **Main Entry Point** | `strix.interface.main:main` | [CONTRIBUTING.md:38-41]() |
| **Build Backend** | Hatchling (`scripts/tui_sidecar_hook.py`) | [CONTRIBUTING.md:117-131]() |

### Development Toolchain Mapping

The following diagram maps developer tools and build infrastructure to their corresponding code entities in the codebase, bridging natural language spaces to code entities.

Title: "Development toolchain and code entity mapping"

```mermaid
graph TB
    subgraph "Developer_Machine"
        UV["uv"]
        Python["Python3.12+"]
        PreCommit["pre-commit"]
        GoRuntime["Go1.24.x"]
    end

    subgraph "Quality_Tools"
        Mypy["mypy"]
        Ruff["ruff"]
        Pytest["pytest"]
        Bandit["bandit"]
    end

    subgraph "Code_Entity_Space"
        MainEntry["strix.interface.main:main"]
        BaseAgent["strix.agents.base:BaseAgent"]
        DockerRuntime["strix.runtime.docker:DockerRuntime"]
        SkillsDir["strix/skills/"]
        TUISidecar["strix/interface/tui"]
    end

    subgraph "Build_Artifacts"
        Hatchling["hatchling"]
        Wheel["dist/*.whl"]
        PyInstaller["pyinstaller"]
        BuildHook["scripts/tui_sidecar_hook.py"]
    end

    UV --> Python
    UV --> MainEntry
    PreCommit --> Mypy
    PreCommit --> Ruff
    GoRuntime --> BuildHook
    
    Mypy --> BaseAgent
    Ruff --> MainEntry
    Pytest --> BaseAgent
    Bandit --> DockerRuntime

    MainEntry --> Hatchling
    BuildHook --> Hatchling
    Hatchling --> Wheel
    Wheel --> PyInstaller
```

Sources: [CONTRIBUTING.md:5-31](), [Makefile:1-95]()

---

## 12.1 Development Environment Setup

Local development requires Python 3.12+, Docker, `uv`, and Go 1.24.x (for TUI development) [CONTRIBUTING.md:7-13](). Developers use `make setup-dev` to install dependencies and configure `pre-commit` hooks [CONTRIBUTING.md:25-30]().

For detailed instructions on environment setup, local iteration loops, and contributor workflows, see [Development Environment Setup](#12.1).

Sources: [CONTRIBUTING.md:5-42]()

---

## 12.2 Code Quality and Testing

Strix enforces strict automated checks. Linting and formatting are managed by `ruff`, type checking by `mypy` and `pyright`, and security audits by `bandit` [Makefile:38-58](). The test suite uses `pytest` for robust test execution.

For details on configuration flags, test suite layout, conftest fixtures, and regression tests, see [Code Quality and Testing](#12.2).

Sources: [Makefile:38-62](), [CONTRIBUTING.md:55-73]()

---

## 12.3 Building and Packaging

Releases and local distribution packages are compiled using build hooks (`scripts/tui_sidecar_hook.py`) that bundle the Go Bubble Tea TUI binary (`strix-tui`) into platform-specific wheels [CONTRIBUTING.md:117-131](). Standalone binaries are packaged using PyInstaller configuration specs [CONTRIBUTING.md:130-132]().

### Build Pipeline Flow

Title: "Build pipeline flow and sidecar embedding"

```mermaid
graph LR
    GoSource["strix/interface/tui"] --> Hook["scripts/tui_sidecar_hook.py"]
    PythonSource["strix/"] --> Hatch["hatchling"]
    Hook --> Hatch
    Hatch --> Wheel["dist/*.whl"]
    Wheel --> Spec["strix.spec"]
    Spec --> Binary["Standalone Binary"]
```

Sources: [CONTRIBUTING.md:117-131](), [Makefile:81-83]()

---

## 12.4 CI/CD Integration

Strix is designed to execute headlessly in continuous integration pipelines. Headless runs use diff-scope scanning against pull request commits and return exit code `2` when vulnerabilities are detected.

Title: "CI/CD execution flow and code entity mapping"

```mermaid
graph TB
    subgraph "Pipeline_Triggers"
        GitHubAction["github-actions.yml"]
        HeadlessCLI["strix.interface.main:main"]
    end

    subgraph "Execution_Engine"
        DiffScope["strix.core.scope"]
        ScanRunner["strix.agents.runner"]
        ExitHandler["strix.interface.cli"]
    end

    subgraph "Artifact_Outputs"
        SarifExport["findings.sarif"]
        ExitCode["Exit Code 2 (Findings)"]
    end

    GitHubAction --> HeadlessCLI
    HeadlessCLI --> DiffScope
    DiffScope --> ScanRunner
    ScanRunner --> ExitHandler
    ExitHandler --> SarifExport
    ExitHandler --> ExitCode
```

For configuration templates, secret management, exit code semantics, and SARIF upload procedures, see [CI/CD Integration](#12.4).

Sources: [CONTRIBUTING.md:1-147]()

---

## 12.5 Documentation and Repository Meta

Documentation source files reside in the `docs/` directory and follow structured configuration [docs/contributing.mdx:1-45](). Repository maintenance assets include issue templates, contribution guidelines [CONTRIBUTING.md:1-147](), and community resources [CONTRIBUTING.md:133-147]().

For details on documentation site structure, configuration assets, and repository metadata, see [Documentation and Repository Meta](#12.5).

Sources: [CONTRIBUTING.md:1-147](), [docs/contributing.mdx:1-113]()

---

