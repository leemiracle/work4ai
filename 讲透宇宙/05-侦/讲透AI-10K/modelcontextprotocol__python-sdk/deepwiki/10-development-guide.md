<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/python-sdk · page 10 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/test-quality/SKILL.md](.claude/skills/test-quality/SKILL.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [RELEASE.md](RELEASE.md)
- [examples/README.md](examples/README.md)
- [scripts/test](scripts/test)
- [scripts/update_readme_snippets.py](scripts/update_readme_snippets.py)

</details>



This page provides an overview of the development practices, tooling, and workflows for contributing to the MCP Python SDK. It covers the core development cycle, code quality standards, testing requirements, and CI/CD pipeline architecture.

For detailed setup instructions, see [Development Environment Setup](#10.1). For comprehensive testing practices, see [Testing Guidelines](#10.2). For CI/CD workflow details, see [CI/CD Pipeline](#10.3).

## Development Workflow Overview

The MCP Python SDK follows a strict, automated development workflow centered on the `uv` package manager. All pull requests require a corresponding issue, and developers are encouraged to validate ideas with maintainers before starting work [CONTRIBUTING.md:9-13](). The repository currently uses `main` for V2 development and `v1.x` for stable releases [AGENTS.md:7-15]().

```mermaid
graph TB
    DEV["Developer"]
    
    subgraph "Local Development"
        EDIT["Edit Code"]
        UV["uv Package Manager"]
        PRECOMMIT["pre-commit Hooks"]
        
        EDIT --> PRECOMMIT
        PRECOMMIT --> UV
    end
    
    subgraph "Code Quality Checks"
        RUFF["ruff format/check"]
        PYRIGHT["pyright"]
        PYTEST["pytest + coverage"]
        
        UV --> RUFF
        UV --> PYRIGHT
        UV --> PYTEST
    end
    
    subgraph "Git Operations"
        COMMIT["git commit"]
        PUSH["git push"]
        PR["Pull Request"]
        
        PRECOMMIT --> COMMIT
        COMMIT --> PUSH
        PUSH --> PR
    end
    
    subgraph "CI Pipeline"
        CHECK_WF["check.yml workflow"]
        CONF_WF["conformance.yml"]
        
        PR --> CHECK_WF
        PR --> CONF_WF
    end
    
    subgraph "Automated Actions"
        CHECKS["Pre-commit + Tests"]
        CONF_TEST["Protocol Conformance"]
        MERGE["Merge"]
        
        CHECK_WF --> CHECKS
        CONF_WF --> CONF_TEST
        CHECKS --> MERGE
        CONF_TEST --> MERGE
    end
    
    DEV --> EDIT
```

**Sources:** [CLAUDE.md:1-2](), [CONTRIBUTING.md:42-108](), [AGENTS.md:7-15](), [RELEASE.md:10-17]()

## Package Management with uv

The SDK uses `uv` as the sole package manager; `pip` is forbidden [AGENTS.md:19](). The environment is synchronized using `uv sync` which respects the lockfile and installs all optional dependencies [CONTRIBUTING.md:63-65]().

### Core uv Commands

| Operation | Command | Notes |
|-----------|---------|-------|
| Install dependencies | `uv sync --frozen --all-extras --dev` | Standard dev setup [CONTRIBUTING.md:64]() |
| Run tests | `uv run --frozen pytest` | Executes test suite [AGENTS.md:54]() |
| Run type checking | `uv run pyright` | Mandatory type validation [CONTRIBUTING.md:98]() |
| Run linting | `uv run ruff check .` | Checks style and logic [CONTRIBUTING.md:104]() |
| Run with Python version | `uv run --frozen --python 3.10 pytest` | Cross-version testing [AGENTS.md:28-29]() |

### Development Rules
- **Python Version**: 3.10+ is required [CONTRIBUTING.md:57]().
- **Lockfile**: The `uv.lock` file must be kept up to date. Updates are performed with `uv lock --upgrade-package <package>` [AGENTS.md:30]().
- **Dependency Floors**: Floors are not raised for CVEs alone unless new functionality is required [AGENTS.md:32-35]().

**Sources:** [AGENTS.md:19-35](), [CONTRIBUTING.md:57-65]()

## Code Quality Standards

All code must pass automated quality checks. Type hints are required for all code, and public APIs must include docstrings with `Raises:` sections where appropriate [AGENTS.md:39-42]().

```mermaid
graph LR
    subgraph "Pre-commit Hooks"
        HOOK[".pre-commit-config.yaml"]
        PRETTIER["prettier<br/>(YAML/JSON)"]
        RUFF_HOOK["ruff-format / ruff<br/>(Python)"]
        SNIPPETS["readme-snippets<br/>(Doc Sync)"]
    end
    
    subgraph "Ruff Tools"
        FORMAT["ruff format"]
        CHECK["ruff check --fix"]
    end
    
    subgraph "Type System"
        PYRIGHT_RUN["pyright"]
    end
    
    subgraph "CI Enforcement"
        CHECK_WF["check.yml"]
        TEST_SCRIPT["scripts/test"]
    end

    HOOK --> PRETTIER
    HOOK --> RUFF_HOOK
    HOOK --> SNIPPETS
    RUFF_HOOK --> FORMAT
    RUFF_HOOK --> CHECK
    HOOK --> PYRIGHT_RUN
    CHECK_WF --> TEST_SCRIPT
```

### Ruff and Pyright
- **Ruff**: Used for linting and formatting. It follows PEP 8 and project-specific rules [.pre-commit-config.yaml:31-44]().
- **Pyright**: Mandatory type checking. `uv run pyright` must pass before submission [CONTRIBUTING.md:98]().

### Pre-commit Hooks
The [.pre-commit-config.yaml]() configures several local hooks:
- **ruff-format**: Formats Python code using `uv run --frozen ruff format` [.pre-commit-config.yaml:31-37]().
- **pyright**: Runs type checks [.pre-commit-config.yaml:45-50]().
- **readme-snippets**: Ensures code examples in `README.md` match source files in `docs_src/` via `scripts/update_readme_snippets.py` [.pre-commit-config.yaml:57-62]().

**Sources:** [AGENTS.md:37-49](), [CONTRIBUTING.md:122-128](), [.pre-commit-config.yaml:1-63]()

## Testing Requirements

The SDK enforces a 100% coverage requirement (`fail_under = 100`) [AGENTS.md:84](). Tests must be fast, deterministic, and prefer in-memory execution [AGENTS.md:59-60]().

### Coverage and Frameworks
- **Framework**: `pytest` is used. Async tests must use `anyio`, not `asyncio` [AGENTS.md:54-55]().
- **No Test Classes**: Write plain top-level `test_*` functions; do not use `Test` prefixed classes [AGENTS.md:56-58]().
- **Determinism**: `anyio.sleep()` is forbidden except for testing time-based features. Use `anyio.Event` or stream synchronization instead [AGENTS.md:67-70]().

### Test Execution Script
The `./scripts/test` script manages the coverage lifecycle:
- **Execution**: Runs `pytest -n auto` for parallel execution [scripts/test:6]().
- **Strict Coverage**: Uses `strict-no-cover` to fail if lines marked `# pragma: no cover` are actually executed [scripts/test:11]().
- **Frozen Environment**: Sets `UV_FROZEN=1` to ensure `uv` does not touch the lockfile during test runs [scripts/test:11]().

### Protocol Conformance
Features from the 2026-07-28 specification must have matching tests in the [conformance suite](https://github.com/modelcontextprotocol/conformance) [AGENTS.md:76-80]().

**Sources:** [AGENTS.md:51-81](), [scripts/test:1-12](), [.claude/skills/test-quality/SKILL.md:1-85]()

## CI/CD Pipeline & Releases

The SDK uses GitHub Actions to validate every commit across a matrix of Python versions (3.10–3.14) and platforms [AGENTS.md:29,87-89]().

### Release Process
- **Stable Releases**: Cut from the `v1.x` branch. The package version is set automatically from the git tag `vX.Y.Z` [RELEASE.md:12-19]().
- **v2 Pre-releases**: Cut from `main` using PEP 440 tags like `v2.0.0aN` [RELEASE.md:23-25]().
- **Distribution**: Every release publishes two distributions, `mcp` and `mcp-types`, which are exact-pinned to each other [RELEASE.md:26-27]().
- **Yanking**: Broken releases are yanked on PyPI; version numbers are never reused [RELEASE.md:65-66]().

**Sources:** [RELEASE.md:1-70](), [AGENTS.md:87-89]()

## Contribution Guidelines

The SDK prioritizes maintainability and consistency over adding capabilities [CONTRIBUTING.md:30]().

### PR Checklist
1. **Issue First**: PRs without a linked issue will be closed [CONTRIBUTING.md:9]().
2. **AI Disclosure**: Contributions using AI must be disclosed in the PR description [CONTRIBUTING.md:17-27]().
3. **Migration Documentation**: Breaking changes must be documented in `docs/migration.md` [AGENTS.md:126-136]().
4. **Target Branch**: Use `main` for new features/v2 rework and `v1.x` for v1 bug fixes [CONTRIBUTING.md:75-83]().

**Sources:** [CONTRIBUTING.md:1-161](), [AGENTS.md:1-15]()

---

