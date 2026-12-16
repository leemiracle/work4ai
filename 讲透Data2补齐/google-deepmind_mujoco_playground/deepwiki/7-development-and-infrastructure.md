<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_playground · page 7 Development and Infrastructure · fetched 2026-11-22 -->

# Development and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [Makefile](Makefile)
- [mujoco_playground/docs/contributing.rst](mujoco_playground/docs/contributing.rst)
- [third_party/reaf_sim/Makefile](third_party/reaf_sim/Makefile)
- [third_party/reaf_sim/docs/contributing.rst](third_party/reaf_sim/docs/contributing.rst)

</details>



This page provides a high-level overview of the development workflows, build tooling, continuous integration, documentation generation, testing infrastructure, and profiling mechanisms used across the MuJoCo Playground repository and its vendored simulation dependency (`third_party/reaf_sim`) [AGENTS.md:54-57](). Development is centered around modern Python tooling (`uv`), strict static analysis, parallelized testing with `pytest`, and containerized or headless CI runners [Makefile:1-58]().

As a parent page, this document outlines the core infrastructure components and links to dedicated child sections for deep technical details.

Sources: [Makefile:1-58](), [AGENTS.md:1-57](), [mujoco_playground/docs/contributing.rst:1-48]()

---

## 7.1 Build, Dependencies and Tooling

Dependency management, virtual environment provisioning, and local developer tasks are coordinated via `uv` and custom `Makefile` targets [Makefile:1-58](), [AGENTS.md:1-27](). Python 3.12–3.13 is required [AGENTS.md:3](). The repository supports multiple hardware configurations through `uv` dependency groups and optional extras (such as `--extra rl`, `--extra so101`, and `--extra yam`) [AGENTS.md:3](). Code formatting, linting, and type checking are enforced via pre-commit hooks using tools like `pyink`, `isort`, and `pyrefly` [AGENTS.md:8-9, 21]().

```mermaid
graph TB
    subgraph "Build & Tooling Pipeline [Code Entity Space]"
        MK["Makefile targets\nsync / sync-cu12 / sync-cpu"] --> UV["uv package manager\npyproject.toml & uv.lock"]
        UV --> VENV[".venv virtual environment"]
        VENV --> FORMAT["Code Formatters\npyink & isort"]
        VENV --> CHECK["Type Checkers & Linters\npyrefly & check-imports"]
        VENV --> PRECOMMIT["Pre-commit Hooks\npre-commit run -a"]
    end
```

For detailed guides on `pyproject.toml` and `uv.lock` configurations, source indexes, overrides, Makefile commands, and formatting utilities, see [Build, Dependencies and Tooling](#7.1).

Sources: [Makefile:1-58](), [AGENTS.md:1-27](), [mujoco_playground/docs/contributing.rst:18-48]()

---

## 7.2 CI/CD, Testing and Releases

Automated testing and continuous integration validate code correctness across multiple target platforms. The test suite leverages `pytest` with parallel execution (`-n auto`) and worker stealing across test directories [Makefile:38-41](). For headless environments, MuJoCo rendering uses `MUJOCO_GL=osmesa` on Linux nodes [Makefile:30-32](). Optional imports are validated via `make check-imports` to ensure hardware SDK extras never load at module scope [Makefile:45-49]().

```mermaid
graph TB
    subgraph "Testing & CI Pipeline [Code Entity Space]"
        TEST["make test\npytest mujoco_playground/"] --> GL["Environment Variable\nMUJOCO_GL=osmesa"]
        GL --> WORKERS["Parallel Runners\n-n auto --dist worksteal"]
        WORKERS --> IMPORTS["Import Verification\nmujoco_playground.import_check"]
        IMPORTS --> CI["GitHub Actions Workflows\nci.yml & pypi.yml"]
    end
```

For complete documentation on GitHub Actions configuration, test matrix setups, test layouts, release workflows, and changelog maintenance, see [CI/CD, Testing and Releases](#7.2).

Sources: [Makefile:30-49](), [mujoco_playground/docs/contributing.rst:40-58]()

---

## 7.3 Documentation and Profiling

Documentation is generated using Sphinx within `mujoco_playground/docs` and `third_party/reaf_sim/docs`, supporting local preview servers via `make docs` and `make serve-docs` [Makefile:52-58](). Performance analysis and benchmarking are supported through dedicated scripts under `profiling/` and `_src/benchmark.py`, tracking simulation throughput and rendering bottlenecks [.gitignore:12-14](), [Makefile:52-58]().

For a complete walkthrough of Sphinx configuration, ReadTheDocs integration, user guides, profiling scripts, and benchmark configurations, see [Documentation and Profiling](#7.3).

Sources: [.gitignore:12-14](), [Makefile:52-58](), [mujoco_playground/docs/contributing.rst:44-47]()

---

