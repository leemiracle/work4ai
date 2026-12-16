<!-- source: DeepWiki mcp.deepwiki.com · repo NevaMind-AI/memU · page 9 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.txt](LICENSE.txt)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [assets/banner.png](assets/banner.png)
- [assets/benchmark.png](assets/benchmark.png)
- [assets/star.gif](assets/star.gif)
- [assets/usecase/ai_companion-0000.jpg](assets/usecase/ai_companion-0000.jpg)
- [pyproject.toml](pyproject.toml)

</details>



This guide provides comprehensive information for developers who want to contribute to the memU project, including setup instructions, development workflows, testing procedures, and release processes.

**Scope:** This page covers the overall development process and toolchain. For detailed information on specific aspects, see:
- **Project directory layout**: [Project Structure](#9.1)
- **Local build instructions**: [Building from Source](#9.2)
- **Contribution workflow**: [Contributing Guidelines](#9.3)
- **Test suite documentation**: [Testing and Quality Assurance](#9.4)
- **Release automation**: [Release Pipeline](#9.5)

---

## Development Prerequisites

memU requires the following tools and versions:

| Tool | Version | Purpose |
|------|---------|---------|
| Python | `>=3.13` | Primary language runtime |
| Rust | `stable` | Builds `memu._core` native extension |
| uv | Latest | Python package and dependency management |
| maturin | `>=1.0,<2.0` | Python-Rust build backend |

**Optional dependencies:**
- PostgreSQL development libraries (for `postgres` extra: `pip install memu-py[postgres]`)
- LangGraph packages (for `langgraph` extra: `pip install memu-py[langgraph]`)
- Claude SDK (for `claude` extra: `pip install memu-py[claude]`)

**Sources:** [pyproject.toml:10-10](), [pyproject.toml:33-35](), [pyproject.toml:69-72]()

---

## Development Environment Setup

### Quick Start

```bash
# 1. Fork the repository on GitHub
# 2. Clone your fork locally
git clone https://github.com/YOUR_USERNAME/MemU.git
cd MemU

# 3. Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 4. Install development dependencies and pre-commit hooks
make install

# 5. Verify setup by running tests
make test
```

**Sources:** [CONTRIBUTING.md:28-42](), [pyproject.toml:10-10]()

### Dependency Groups

The project defines modular dependency groups in `pyproject.toml` to keep the environment lean.

```mermaid
graph TB
    ALL["All Dependencies"]
    CORE["Core Runtime<br/>(always installed)"]
    DEV["dev group"]
    DOCS["docs group"]
    LINT["lint group"]
    TEST["test group"]
    
    ALL --> CORE
    ALL --> DEV
    DEV --> DOCS
    DEV --> LINT
    DEV --> TEST
    
    CORE -.-> C1["defusedxml"]
    CORE -.-> C2["httpx"]
    CORE -.-> C3["numpy"]
    CORE -.-> C4["openai"]
    CORE -.-> C5["pydantic"]
    CORE -.-> C6["sqlmodel"]
    CORE -.-> C7["alembic"]
    CORE -.-> C8["pendulum"]
    CORE -.-> C9["langchain-core"]
    CORE -.-> C10["lazyllm"]
    
    DOCS -.-> D1["mkdocs"]
    DOCS -.-> D2["mkdocs-material"]
    DOCS -.-> D3["mkdocstrings"]
    
    LINT -.-> L1["deptry"]
    LINT -.-> L2["mypy"]
    LINT -.-> L3["pre-commit"]
    LINT -.-> L4["ruff"]
    
    TEST -.-> T1["pytest"]
    TEST -.-> T2["pytest-asyncio"]
    TEST -.-> T3["pytest-cov"]
```

**Sources:** [pyproject.toml:20-31](), [pyproject.toml:42-67]()

---

## Development Workflow Overview

The contribution process follows a standard fork-and-pull-request model with strict linting enforcement.

```mermaid
flowchart LR
    START["Developer<br/>Local Machine"]
    FORK["Fork & Clone<br/>GitHub Repo"]
    BRANCH["Create Branch<br/>feature/ or bugfix/"]
    
    subgraph LOCAL["Local Development Cycle"]
        EDIT["Edit Code<br/>src/memu/**/*.py"]
        TEST["Run Tests<br/>make test"]
        LINT["Check Style<br/>make check"]
    end
    
    COMMIT["Commit Changes<br/>Conventional Commits"]
    PUSH["Push to Fork"]
    PR["Open Pull Request<br/>to main branch"]
    
    subgraph CI["GitHub Actions CI"]
        CI_BUILD["build.yml<br/>Checks style & tests"]
        CI_PASS{Pass?}
    end
    
    REVIEW["Code Review<br/>Maintainers"]
    MERGE["Merge to main"]
    
    START --> FORK
    FORK --> BRANCH
    BRANCH --> EDIT
    EDIT --> TEST
    TEST --> LINT
    LINT --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    PR --> CI_BUILD
    CI_BUILD --> CI_PASS
    CI_PASS -->|Yes| REVIEW
    CI_PASS -->|No| EDIT
    REVIEW --> MERGE
```

**Sources:** [CONTRIBUTING.md:106-133](), [CONTRIBUTING.md:136-157]()

---

## Build System Architecture

memU uses a **Python-Rust hybrid architecture** built with `maturin`. This allows high-performance core logic in Rust while maintaining a clean Python interface.

```mermaid
graph TB
    subgraph "Source Components"
        PY_SRC["src/memu/**/*.py<br/>Python Logic"]
        RS_CORE["memu._core<br/>Rust Native Extension"]
        CLI["memu-server<br/>memu.server.cli:main"]
    end
    
    subgraph "Build System"
        MATURIN["maturin backend"]
        UV["uv package manager"]
    end
    
    subgraph "Distribution"
        WHEEL["Python Wheel<br/>(.whl)"]
        PYPI["PyPI Repository"]
    end
    
    PY_SRC --> MATURIN
    RS_CORE --> MATURIN
    MATURIN --> WHEEL
    UV --> MATURIN
    WHEEL --> PYPI
    CLI --> PY_SRC
```

### Key Build Configuration

**[tool.maturin]** section in `pyproject.toml`:
- `module-name`: `memu._core` [pyproject.toml:38-38]()
- `python-packages`: `["memu"]` [pyproject.toml:39-39]()
- `python-source`: `src` [pyproject.toml:40-40]()

**Sources:** [pyproject.toml:33-40](), [pyproject.toml:79-80]()

---

## Common Development Commands

The `Makefile` simplifies frequent development tasks.

| Command | Purpose | Underlying Tools |
|---------|---------|------------------|
| `make install` | Create venv and install dependencies | `uv sync`, `pre-commit install` |
| `make test` | Run tests with coverage | `pytest`, `pytest-cov` |
| `make check` | Run all quality checks | `uv lock`, `pre-commit`, `mypy`, `deptry` |

### Style Check Components

```bash
# Individual checks (called by make check)
uv run mypy src tests                  # Static type checking
uv run deptry src                      # Check for obsolete dependencies
uv run pre-commit run -a               # Linting and formatting (ruff)
```

**Sources:** [Makefile:1-23](), [CONTRIBUTING.md:44-50]()

---

## Code Quality Tools Configuration

### mypy (Type Checking)

Configuration in `[tool.mypy]` section:
- **Target**: Python 3.13 [pyproject.toml:88-88]()
- **Strictness**: `disallow_untyped_defs = true` [pyproject.toml:89-89]()
- **Overrides**: Relaxed for `tests/` [pyproject.toml:97-103]() and `memu.client.openai_wrapper` [pyproject.toml:112-116]().

### ruff (Linting and Formatting)

memU uses `ruff` with a 120-character line length [pyproject.toml:119-119]().
- **Selected Rules**: `YTT`, `S` (Bandit), `B` (Bugbear), `A`, `C4`, `T10`, `SIM`, `I` (Isort), `C90`, `E`, `W`, `F`, `PGH`, `UP`, `RUF`, `TRY` [pyproject.toml:123-154]().
- **Ignores**: `E501` (LineTooLong), `E731` (DoNotAssignLambda) [pyproject.toml:155-160]().

### pytest (Testing)

Configuration in `[tool.pytest.ini_options]`:
- **Paths**: `tests/` [pyproject.toml:177-177]()
- **Async**: `asyncio_mode = "auto"` [pyproject.toml:180-180]()
- **Coverage**: Measures `memu` package, skipping empty files [pyproject.toml:169-174]().

---

## Release Pipeline

The release process is automated via `release-please`.

1. **Versioning**: Managed by `release-please` based on conventional commits [CHANGELOG.md:1-3]().
2. **Artifacts**: Wheels and Source Distributions (`sdist`) are built using `maturin`.
3. **Distribution**: Packages are published to PyPI.
4. **CLI**: The `memu-server` entrypoint is registered for distribution [pyproject.toml:79-80]().

**Sources:** [pyproject.toml:1-40](), [CHANGELOG.md:1-10]()

---

## Detailed Development Sub-pages

For deeper technical details, please refer to the child pages:

- **[Project Structure](#9.1)** — Deep dive into the `src/memu` directory layout.
- **[Building from Source](#9.2)** — Step-by-step compilation and environment sync.
- **[Contributing Guidelines](#9.3)** — Detailed coding standards and PR templates.
- **[Testing and Quality Assurance](#9.4)** — Overview of the test suites and coverage reports.
- **[Release Pipeline](#9.5)** — Details on the GitHub Actions release workflow.

---

