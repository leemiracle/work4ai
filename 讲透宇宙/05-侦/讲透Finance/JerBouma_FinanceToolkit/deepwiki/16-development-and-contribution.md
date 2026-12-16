<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceToolkit · page 16 Development and Contribution · fetched 2026-11-12 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linting.yml](.github/workflows/linting.yml)
- [.github/workflows/unit_tests.yml](.github/workflows/unit_tests.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/Finance Toolkit - 12. Econometrics Module.ipynb](examples/Finance Toolkit - 12. Econometrics Module.ipynb)
- [medium.pdf](medium.pdf)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides an overview of the FinanceToolkit development infrastructure, contribution workflow, and code quality standards. The FinanceToolkit supports multiple package managers (`poetry`, `uv`, `pip`), uses `hatchling` as its build backend, and enforces quality standards through pre-commit hooks and GitHub Actions CI/CD workflows.

This page is divided into four sub-sections:
- **[Development Setup](#16.1)**: Environment setup, pre-commit hooks, and linting tools.
- **[Testing Infrastructure](#16.2)**: Pytest framework, test data management, and API mocking.
- **[Package Management and CI/CD](#16.3)**: Multi-tool support, build system, and GitHub workflows.
- **[Project Structure and Architecture](#16.4)**: Controller-model pattern and module organization.

For end-user installation and usage, see [Installation and Setup](#1.1) and [Overview](#1).

## Package Manager Support

The FinanceToolkit supports multiple package management workflows, providing flexibility for different development environments.

**Package Management Options**

```mermaid
graph TB
    subgraph "Package Managers"
        Poetry["poetry.lock<br/>Poetry workflow"]
        UV["uv.lock<br/>UV workflow"]
        Pip["requirements.txt<br/>pip workflow"]
    end
    
    subgraph "Configuration"
        PyProject["pyproject.toml<br/>Project metadata<br/>Dependencies<br/>Tool configs"]
    end
    
    subgraph "Build System"
        Hatchling["hatchling<br/>Build backend"]
        Wheel["wheel packages"]
        SDist["source distributions"]
    end
    
    PyProject --> Poetry
    PyProject --> UV
    PyProject --> Pip
    
    PyProject --> Hatchling
    Hatchling --> Wheel
    Hatchling --> SDist
    
    Poetry -.-> DevEnv["Development Environment"]
    UV -.-> DevEnv
    Pip -.-> DevEnv
```

| Package Manager | Installation Command | Lock File | Use Case |
|----------------|---------------------|-----------|----------|
| **Poetry** | `poetry install` | `poetry.lock` | Traditional dependency resolution |
| **UV** | `uv sync` | `uv.lock` | Fast alternative, current CI/CD standard |
| **pip** | `pip install -e .` | `requirements.txt` | Simple setup for lightweight environments |

The project uses `hatchling` as its build backend, configured in `pyproject.toml` [pyproject.toml:109-111](). Dependencies are split between core requirements and optional extras like `econometrics` and `mcp` [pyproject.toml:44-70]().

Sources: [pyproject.toml:103-111](), [uv.lock:1-17]()

## Development Dependencies

The FinanceToolkit defines a comprehensive `dev` dependency group for contributors, managed via `uv` or `poetry`.

**Key Development Tools**

| Category | Tool | Purpose |
|-----------|---------|---------|
| **Testing** | `pytest`, `pytest-cov`, `pytest-recording` | Core testing and coverage [pyproject.toml:82-88]() |
| **Formatting** | `black[jupyter]` | Code formatting for `.py` and `.ipynb` [pyproject.toml:84]() |
| **Linting** | `ruff` | Fast linting and import sorting [pyproject.toml:92]() |
| **Quality** | `codespell` | Spell checking across the codebase [pyproject.toml:85]() |
| **Notebooks** | `ipykernel`, `jupyter`, `nbconvert` | Example development and testing [pyproject.toml:83,97-98]() |

The `uv` package manager is configured to use the `dev` group by default [pyproject.toml:103-104]().

Sources: [pyproject.toml:81-101]()

## Code Quality Pipeline

The FinanceToolkit enforces strict code quality through `pyproject.toml` configurations and pre-commit hooks.

**Quality Tools and Configuration**

```mermaid
graph LR
    subgraph "Pre-commit Hooks"
        Black["black<br/>Auto-format code"]
        Ruff["ruff<br/>Fast linting"]
        Codespell["codespell<br/>Spell check"]
    end
    
    subgraph "CI/CD Workflows"
        UnitTests["unit_tests.yml<br/>pytest execution"]
        Linting["linting.yml<br/>General linting"]
    end
    
    subgraph "pyproject.toml"
        RuffConfig["tool.ruff<br/>Line length: 122<br/>Select rules: E,W,F,Q,S,UP,I,PD,SIM,PLC,PLE,PLR,PLW"]
        BlackConfig["tool.black<br/>Target: py313"]
        SpellConfig["tool.codespell<br/>Ignore words list"]
    end
    
    Black --> BlackConfig
    Ruff --> RuffConfig
    Codespell --> SpellConfig
    
    Linting --> UnitTests
```

**Tool Configurations**

| Section | Key Configuration | Line Reference |
|---------|------------------|----------------|
| `[tool.ruff]` | `line-length = 122`, Selects: E, W, F, Q, S, UP, I, PD, SIM, PLC, PLE, PLR, PLW | [pyproject.toml:125-142]() |
| `[tool.black]` | `target-version = ["py313"]` | [pyproject.toml:121-123]() |
| `[tool.codespell]` | `ignore-words-list = 'te,hsi,amplitud,nam,tha,plaform,ine,daa,pring,pezier,trough,zar'` | [pyproject.toml:179-181]() |

The `ruff` linter ignores specific rules to accommodate financial modeling complexities, such as `S107` (eval/exec risks) which is required for custom ratio functionality [pyproject.toml:144-158]().

Sources: [pyproject.toml:121-182](), [.pre-commit-config.yaml:1-42]()

## CI/CD Workflows

The FinanceToolkit uses GitHub Actions for continuous integration, testing across multiple Python versions.

**Workflow Details**

| Workflow | File | Python Versions | Key Commands |
|----------|------|----------------|--------------|
| **Unit Tests** | `unit_tests.yml` | 3.11, 3.12, 3.13, 3.14 | `uv sync --extra mcp`, `uv run pytest` |
| **General Linting** | `linting.yml` | 3.13 | `black --check`, `ruff check`, `codespell` |

The `unit_tests.yml` workflow uses a matrix strategy to ensure compatibility across Python 3.11 to 3.14 [ .github/workflows/unit_tests.yml:12-16](). It utilizes `uv` for fast dependency synchronization [ .github/workflows/unit_tests.yml:25-29]().

Sources: [.github/workflows/unit_tests.yml:1-32](), [.github/workflows/linting.yml:1-41]()

## Contribution Workflow

The FinanceToolkit follows a standard Model-Controller architecture. Contributors should identify where their changes fit within this structure.

**End-to-End Contribution Flow**

```mermaid
graph TB
    subgraph "Local Development"
        Fork["Fork Repository"]
        Clone["git clone"]
        Install["uv sync"]
        Branch["git checkout -b feature/contribution"]
        Code["Write Code (Model/Controller)"]
        PreCommit["Pre-commit Hooks"]
        LocalTest["uv run pytest"]
        Push["git push origin feature/contribution"]
    end
    
    subgraph "GitHub CI/CD"
        PR["Create Pull Request"]
        UnitTests["unit_tests.yml<br/>Py 3.11-3.14"]
        Linting["linting.yml<br/>black/ruff/codespell"]
    end
    
    Fork --> Clone
    Clone --> Install
    Install --> Branch
    Branch --> Code
    Code --> PreCommit
    PreCommit --> LocalTest
    LocalTest --> Push
    Push --> PR
    PR --> UnitTests
    PR --> Linting
```

**Architectural Guidance for Contributors**
- **_controller modules**: Orchestrate data flow (e.g., `Toolkit` class) [CONTRIBUTING.md:14]().
- **_model modules**: Handle data acquisition and raw calculations (e.g., `profitability_model.py`) [CONTRIBUTING.md:15]().
- **Separation of Concerns**: Models should work independently of controllers to maintain flexibility [CONTRIBUTING.md:37]().

Sources: [CONTRIBUTING.md:10-50](), [.github/workflows/unit_tests.yml:1-32]()

## Build System and Distribution

The FinanceToolkit uses `hatchling` as its build backend, producing both wheel and source distributions.

| Configuration | Value | Reference |
|--------------|-------|---------|
| Build Backend | `hatchling.build` | [pyproject.toml:111]() |
| Included Files | `financetoolkit/**` | [pyproject.toml:118]() |
| Version | `2.2.0` | [pyproject.toml:3]() |

The build process respects `.gitignore`, excluding artifacts like `cached/`, `__pycache__/`, and local environment folders while ensuring normalization CSVs and example datasets are preserved [ .gitignore:1-199]().

For details on setting up your environment, see **[Development Setup](#16.1)**.
For details on the testing suite, see **[Testing Infrastructure](#16.2)**.
For details on the build process, see **[Package Management and CI/CD](#16.3)**.
For details on the code organization, see **[Project Structure and Architecture](#16.4)**.

Sources: [pyproject.toml:1-120](), [.gitignore:1-198]()

---

