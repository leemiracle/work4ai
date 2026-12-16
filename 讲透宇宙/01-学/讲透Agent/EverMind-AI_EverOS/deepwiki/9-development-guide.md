<!-- source: DeepWiki mcp.deepwiki.com · repo EverMind-AI/EverOS · page 9 Development Guide · fetched 2026-11-13 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [docs/engineering.md](docs/engineering.md)
- [scripts/check_file_sizes.py](scripts/check_file_sizes.py)
- [tests/unit/test_scripts/test_check_file_sizes.py](tests/unit/test_scripts/test_check_file_sizes.py)

</details>



The Development Guide provides a comprehensive overview of the standards, practices, and infrastructure required to contribute to EverOS. The project follows a strict **Domain-Driven Design (DDD)** layered architecture and an **asynchronous-first** programming model to ensure scalability and maintainability.

## 🚀 Quick Start for Developers

EverOS is designed to be lightweight, requiring no external Docker or database services as it relies on Markdown, SQLite, and LanceDB [CONTRIBUTING.md:85-87]().

1.  **Environment Setup**: Clone the repository and install dependencies using `uv` and the provided Makefile: `make install` [docs/engineering.md:28](). This command installs both dependencies and pre-commit hooks (including `gitlint` for commit messages) [Makefile:34-36]().
2.  **Configuration**: Initialize the environment to generate local configuration: `everos init` [CONTRIBUTING.md:94]().
3.  **Verification**: Run the full suite of linting and tests: `make ci` [docs/engineering.md:34]().
4.  **Formatting**: Use `make format` to auto-fix code style issues using Ruff [docs/engineering.md:29]().

**Sources:** [docs/engineering.md:28-50](), [Makefile:34-36](), [CONTRIBUTING.md:85-94]()

---

## 🏛️ Architecture and Coding Standards

EverOS enforces a strict unidirectional dependency flow: `entrypoints → service → memory → infra` [CONTRIBUTING.md:110-111](). This is programmatically enforced via `import-linter` during the linting phase [Makefile:41]().

### Core Architectural Rules
*   **Layered DDD**: The codebase is divided into 4 primary layers: `entrypoints`, `service`, `memory`, and `infra`, supported by `component`, `core`, and `config` [CONTRIBUTING.md:110-111]().
*   **Async Constraints**: The framework is built on `asyncio` and `anyio`. All I/O operations must be non-blocking.
*   **Datetime Discipline**: Direct calls to `datetime.now()` or `time.time()` are forbidden. Use the centralized `everos.component.utils.datetime` utility. This is a **hard gate** enforced by `scripts/check_datetime_discipline.py` [Makefile:88-93](), [docs/engineering.md:96]().
*   **Language Policy**: All code, comments, and documentation must be in English. CJK characters are restricted to specific allowlists and scanned by `make check-cjk` [CONTRIBUTING.md:105-106]().
*   **Public Facades**: Every package must contain an `__init__.py` that re-exports the public API [CONTRIBUTING.md:108-109]().
*   **Path-Traversal Hardening**: Version 1.2.3 introduced `sanitize_dirname` in the persistence layer to prevent path traversal (CWE-22) in knowledge and skill storage.

For detailed implementation rules, see **[Architecture and Coding Standards](#9.1)**.

### System Entity Mapping
The following diagram bridges high-level architectural layers to their corresponding code packages and the storage "three-piece set".

**Diagram: System Layer to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Entrypoints_Layer"
        CLI["src/everos/entrypoints/cli/"]
        API["src/everos/entrypoints/api/"]
    end

    subgraph "Service_Layer"
        MEMORIZE_SVC["src/everos/service/memorize.py"]
        SEARCH_SVC["src/everos/service/search.py"]
        KNOWLEDGE_SVC["src/everos/service/knowledge.py"]
    end

    subgraph "Memory_Domain_Layer"
        EXTRACT_MEM["src/everos/memory/extract/"]
        CASCADE_MEM["src/everos/memory/cascade/"]
        REFLECTION_MEM["src/everos/memory/reflection/"]
    end

    subgraph "Infra_Layer_Persistence"
        MD_WRITER["Markdown_Writer/Reader"]
        SQL_MANAGER["sqlite_manager.py"]
        LANCEDB_MANAGER["lancedb_manager.py"]
    end

    CLI --> MEMORIZE_SVC
    API --> SEARCH_SVC
    MEMORIZE_SVC --> EXTRACT_MEM
    SEARCH_SVC --> LANCEDB_MANAGER
    EXTRACT_MEM --> MD_WRITER
    EXTRACT_MEM --> SQL_MANAGER
```
**Sources:** [CONTRIBUTING.md:110-111](), [docs/engineering.md:13-17]()

---

## 🧪 Testing Infrastructure

The project emphasizes stability through a tiered testing strategy (Unit, Integration, and E2E) and an 80% coverage gate.

*   **Test Organization**: The `tests/` directory mirrors the `src/everos/` package structure.
*   **Execution**:
    *   `make test`: Runs unit tests in `tests/unit` [Makefile:111-112]().
    *   `make integration`: Runs integration tests in `tests/integration` [Makefile:125-126]().
    *   `make cov`: Generates a coverage report and enforces an 80% failure threshold [Makefile:140-141]().
*   **Tiered Validation**: The suite validates behavior across Tier 1 (LLM-only), Tier 2 (+Embedding), and Tier 3 (+Rerank) configurations.
*   **Milvus Integration Tests**: Dedicated integration tests (`integration-milvus` job in CI) ensure compatibility with the Milvus vector database, covering API interactions and data truncation telemetry [ci.yml:129-193]().

For details on writing and running tests, see **[Testing Infrastructure](#9.2)**.

**Sources:** [Makefile:111-112, 125-126, 140-141](), [docs/engineering.md:91-102](), [CONTRIBUTING.md:146-150](), [ci.yml:129-193]()

---

## 🛠️ CI/CD, Scripts, and DevOps

EverOS utilizes GitHub Actions and a robust automation suite to maintain repository hygiene.

*   **CI Pipeline**: Every PR triggers workflows that execute linting, unit tests, integration tests, and package builds [Makefile:143](), [.github/workflows/docs.yml:8-11]().
    *   The `ci.yml` workflow includes jobs for Python 3.12 and 3.13 for unit and integration tests, and a dedicated job for Milvus integration tests [ci.yml:20-193]().
*   **Release Automation**: Tags trigger a PyPI Trusted Publishing workflow that builds, smoke-tests, and drafts a GitHub Release from `CHANGELOG.md`.
*   **Automation Scripts**:
    *   `scripts/check_repo_assets.py`: Blocks committed media like images or videos [Makefile:62-63]().
    *   `scripts/dump_openapi.py`: Ensures the `docs/openapi.json` remains in sync with the FastAPI app [Makefile:104-105]().
    *   `scripts/check_file_sizes.py`: Enforces a 640 KB file-size ceiling on all PRs [docs/engineering.md:70-74](), [Makefile:71](). This script checks changes against the merge base, requiring `fetch-depth: 0` in CI [ci.yml:28](), [scripts/check_file_sizes.py:65-69]().
*   **Docs Validation**: `make docs-check` validates Markdown links and internal consistency [Makefile:49-52]().

For details on the DevOps pipeline and automation scripts, see **[CI/CD, Scripts, and DevOps](#9.3)**.

**Sources:** [Makefile:49-52, 62-63, 71, 104-105, 143](), [docs/engineering.md:70-74, 91-102](), [.github/workflows/docs.yml:8-11](), [ci.yml:20-193, 28](), [scripts/check_file_sizes.py:65-69]()

---

## 🌿 Branching and Contributions

EverOS follows a structured branching and pull request strategy to manage contributions.

### Contribution Workflow
```mermaid
graph TD
    subgraph "Development_Cycle"
        FEAT_BRANCH["feat/<scope>-<desc>"]
        FIX_BRANCH["fix/<scope>-<desc>"]
        DOCS_BRANCH["docs/<scope>-<desc>"]
        CI_BRANCH["ci/<scope>-<desc>"]
    end

    subgraph "Quality_Gates"
        LINT_GATE["make lint"]
        UNIT_TEST_GATE["make test"]
        INTEG_TEST_GATE["make integration"]
        PACKAGE_BUILD_GATE["make package"]
        DOCS_CHECK_GATE["make docs-check"]
        COMMIT_CHECK_GATE["make check-commits"]
        PR_TITLE_CHECK_GATE["make check-pr-title"]
    end

    FEAT_BRANCH --> PR_OPEN["Open Pull Request"]
    FIX_BRANCH --> PR_OPEN
    DOCS_BRANCH --> PR_OPEN
    CI_BRANCH --> PR_OPEN

    PR_OPEN --> LINT_GATE
    PR_OPEN --> UNIT_TEST_GATE
    PR_OPEN --> INTEG_TEST_GATE
    PR_OPEN --> PACKAGE_BUILD_GATE
    PR_OPEN --> DOCS_CHECK_GATE
    PR_OPEN --> COMMIT_CHECK_GATE
    PR_OPEN --> PR_TITLE_CHECK_GATE

    LINT_GATE & UNIT_TEST_GATE & INTEG_TEST_GATE & PACKAGE_BUILD_GATE & DOCS_CHECK_GATE & COMMIT_CHECK_GATE & PR_TITLE_CHECK_GATE --> REVIEW_APPROVAL["Review & Approval"]
    REVIEW_APPROVAL --> MERGE_MAIN["Merge to main (Protected)"]
```

*   **Branch Strategy**: `main` is the default and protected branch. Create scoped branches from `main`: `feat/*`, `fix/*`, `docs/*`, `ci/*`, `chore/*`, `refactor/*` [CONTRIBUTING.md:121-126]().
*   **Commit Messages**: Follow [Conventional Commits](https://www.conventionalcommits.org) (e.g., `type(scope): subject`). This is enforced by `gitlint` in the `commit-msg` hook and CI [docs/engineering.md:109-114](), [.claude/skills/commit/SKILL.md:8-9]().
*   **Pre-commit Hooks**: Local checks are run via `pre-commit` including `ruff`, `trailing-whitespace`, `check-yaml`, `check-toml`, `check-added-large-files` (640KB limit), `check-merge-conflict`, and `detect-private-key` [.pre-commit-config.yaml:5-31]().
*   **Claude Code Integration**: The repo ships with configuration and skills to help automate workflows like `/commit`, `/pr`, and `/new-branch` [docs/engineering.md:120-126](), [.claude/skills/commit/SKILL.md:3](), [.claude/skills/pr/SKILL.md:3](), [.claude/skills/new-branch/SKILL.md:3]().

**Sources:** [CONTRIBUTING.md:121-126](), [docs/engineering.md:83-114, 120-126](), [.claude/skills/commit/SKILL.md:3, 8-9](), [.claude/skills/pr/SKILL.md:3](), [.claude/skills/new-branch/SKILL.md:3](), [.pre-commit-config.yaml:5-31]()

---

## 🔒 Security Policy and Agent Skills

EverOS prioritizes security and provides a clear process for reporting vulnerabilities.

*   **Vulnerability Reporting**: Follow the private process outlined in `SECURITY.md` for reporting security issues [CONTRIBUTING.md:56-57]().
*   **Hardening Posture**: The codebase includes defenses against common vulnerabilities, such as path traversal, upload caps, and file-size gates.
*   **Agent Workflows**: The `.claude/skills` and `.claude/rules` directories define workflows for AI contributors, including skills for `commit`, `new-branch`, `pr`, `release`, and `add-memory-kind`. These skills help enforce development standards and automate routine tasks.

For details on security practices and agent workflows, see **[Security Policy and Agent Skills](#9.4)**.

**Sources:** [CONTRIBUTING.md:56-57]()

---

