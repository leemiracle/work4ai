<!-- source: DeepWiki mcp.deepwiki.com · repo kyutai-labs/pocket-tts · page 8 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page serves as the high-level development guide for Pocket TTS, outlining the core workflows, tools, and standards required to contribute to the codebase. Pocket TTS uses modern Python tooling to ensure fast, reproducible builds and strict code quality.

For detailed technical instructions and deep dives into specific areas, refer to the child pages:
- [Project Setup](#8.1) — Development environment setup using `uv`, dependency management, Python version constraints, and `AGENTS.md` conventions.
- [Testing](#8.2) — Testing strategies, running `pytest` with parallel workers, and test coverage across APIs, CLI, and documentation examples.
- [Code Quality](#8.3) — Code quality standards enforced by `ruff`, static type checking with `ty`, pre-commit hooks, and import rules.
- [Documentation System](#8.4) — MkDocs configuration, Material theme, API documentation generation via `mkdocstrings`, and publishing workflows.

## Development Workflow Overview

The Pocket TTS development lifecycle emphasizes automation through pre-commit hooks, static analysis, and parallelized testing. Contributors use `uv` for package management and script execution [CONTRIBUTING.md:5-37]().

```mermaid
graph TB
    Clone["Clone Repository<br/>git clone"]
    InstallUV["Install uv<br/>package manager"]
    Sync["Install Dependencies<br/>uv sync"]
    PreCommit["Install Pre-commit<br/>uvx pre-commit install"]
    
    subgraph "Development Loop"
        Edit["Edit Code<br/>pocket_tts/*.py"]
        Format["Format Code<br/>uv run ruff format"]
        Lint["Check Linting<br/>uv run ruff check"]
        TypeCheck["Type Check<br/>uv run ty check"]
        Test["Run Tests<br/>uv run pytest -n 3 -v"]
    end
    
    Clone --> InstallUV
    InstallUV --> Sync
    Sync --> PreCommit
    PreCommit --> Edit
    
    Edit --> Format
    Format --> Lint
    Lint --> TypeCheck
    TypeCheck --> Test
    Test --> Edit
```
Sources: [CONTRIBUTING.md:5-37](), [pyproject.toml:1-54]()

## 8.1 Project Setup

Project setup relies on `uv` to manage isolated Python environments and ensure consistent dependency resolution based on `pyproject.toml` and `uv.lock` [pyproject.toml:1-87](). The package enforces Python versions `>=3.10,<3.15` [pyproject.toml:3]() and configures `python-preference = "only-managed"` to ensure robust binary installations [pyproject.toml:86]().

For AI coding assistants, the repository supports context management via `AGENTS.md` and symlink conventions (`CLAUDE.md`, `QWEN.md`) [CONTRIBUTING.md:48-57]().

For detailed setup instructions, environment variables, and toolchain configurations, see [Project Setup](#8.1).

Sources: [pyproject.toml:1-87](), [CONTRIBUTING.md:48-57]()

## 8.2 Testing

The testing infrastructure uses `pytest` with `pytest-xdist` to execute tests across multiple parallel workers (`-n 3`) [CONTRIBUTING.md:33-38](). The test suite covers the public API [AGENTS.md:86](), CLI command execution [AGENTS.md:87](), and verifies that all documentation examples remain valid [AGENTS.md:88]().

For details on running the test suite, writing unit tests, and continuous integration workflows, see [Testing](#8.2).

Sources: [CONTRIBUTING.md:33-38](), [AGENTS.md:86-89]()

## 8.3 Code Quality

Pocket TTS enforces strict code standards using `ruff` for formatting and linting [CONTRIBUTING.md:8-18](), and `ty` for static type checking [CONTRIBUTING.md:20-27](). Code formatting rules enforce a maximum line length of 100 characters [pyproject.toml:58](), LF line endings [pyproject.toml:66](), and strict absolute imports (`ban-relative-imports = "all"`) [pyproject.toml:88-89]().

```mermaid
graph LR
    Code["Source Code<br/>pocket_tts/*.py"] --> RuffFmt["Ruff Format<br/>ruff format"]
    Code --> RuffLint["Ruff Lint<br/>ruff check --fix"]
    Code --> TyCheck["Static Typing<br/>ty check"]
    
    RuffFmt --> PreCommit["Pre-commit Hooks<br/>uvx pre-commit"]
    RuffLint --> PreCommit
    TyCheck --> CI["CI Pipeline"]
```
Sources: [pyproject.toml:57-90](), [CONTRIBUTING.md:8-27]()

For comprehensive rules regarding annotations, import sorting, and lint configurations, see [Code Quality](#8.3).

Sources: [pyproject.toml:57-90](), [CONTRIBUTING.md:8-27]()

## 8.4 Documentation System

Project documentation is built using `mkdocs` with the `mkdocs-material` theme [pyproject.toml:38-40](). API documentation is automatically generated from Python docstrings using the `mkdocstrings-python` plugin [pyproject.toml:41]().

For instructions on building documentation locally, configuring Markdown plugins, and updating API references, see [Documentation System](#8.4).

Sources: [pyproject.toml:34-54]()

---

