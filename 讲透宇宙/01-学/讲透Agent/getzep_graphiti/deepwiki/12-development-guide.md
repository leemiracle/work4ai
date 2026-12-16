<!-- source: DeepWiki mcp.deepwiki.com · repo getzep/graphiti · page 12 Development Guide · fetched 2026-11-13 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-graphiti-core.yml](.github/workflows/release-graphiti-core.yml)
- [.github/workflows/typecheck.yml](.github/workflows/typecheck.yml)
- [.github/workflows/unit_tests.yml](.github/workflows/unit_tests.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/quickstart/README.md](examples/quickstart/README.md)
- [graphiti_core/utils/maintenance/dedup_helpers.py](graphiti_core/utils/maintenance/dedup_helpers.py)
- [signatures/version1/cla.json](signatures/version1/cla.json)

</details>



This guide provides an overview of the development workflow for contributing to Graphiti. It covers environment setup, code quality standards, testing procedures, and the contribution process. For detailed information about specific aspects:

- For contribution guidelines and CLA requirements, see [Contributing Guidelines](#12.1)
- For comprehensive testing documentation, see [Testing Framework](#12.2)
- For detailed environment setup instructions, see [Development Environment Setup](#12.3)
- For code quality tools and CI/CD, see [Code Quality and CI/CD](#12.4)

## Development Environment Setup

Graphiti uses `uv` as its package manager and build tool, providing fast dependency resolution and reproducible builds. The project includes a `Makefile` with commands that wrap common development tasks.

### Prerequisites

- Python 3.10 or higher [CONTRIBUTING.md:73-73]()
- `uv` package manager ([installation instructions](https://docs.astral.sh/uv/getting-started/installation/)) [CONTRIBUTING.md:74-74]()
- Neo4j 5.26+ or FalkorDB (for integration tests) [AGENTS.md:30-31](), [examples/quickstart/README.md:14-22]()
- API keys for supported LLM providers (OpenAI, Anthropic, Gemini, Groq) [CONTRIBUTING.md:82-85](), [AGENTS.md:40-40]()

### Installation Commands

```bash
# Clone the repository
git clone https://github.com/getzep/graphiti
cd graphiti

# Install all dependencies including dev tools
make install
```

The `make install` command in the root `Makefile` executes `uv sync --extra dev` to install all project dependencies including test frameworks, linters, and type checkers [AGENTS.md:7-7]().

Sources: [CONTRIBUTING.md:65-78](), [AGENTS.md:7-7]()

### Environment Configuration

Integration tests require environment variables for external services:

```bash
# LLM provider credentials
export TEST_OPENAI_API_KEY=...
export TEST_OPENAI_MODEL=...
export TEST_ANTHROPIC_API_KEY=...

# Neo4j database connection
export TEST_URI=neo4j://...
export TEST_USER=...
export TEST_PASSWORD=...
```

Sources: [CONTRIBUTING.md:79-90](), [examples/quickstart/README.md:33-54]()

## Development Workflow

### Workflow Overview

The workflow follows a standard fork-and-pull-request model with automated quality gates. Contributors are encouraged to pick up issues tagged "good first issue" or "help wanted" [CONTRIBUTING.md:11-13](). For new features or PRs over 500 LOC, an RFC (Request for Comments) issue is mandatory before submitting code [CONTRIBUTING.md:43-55]().

### Natural Language Space to Code Entity Space

The following diagram maps high-level development actions to the specific code entities and tools used in the Graphiti repository.

```mermaid
graph TD
    subgraph "Natural_Language_Intent"
        NL_Bug["Fix a bug"]
        NL_Feature["Add a feature"]
        NL_Provider["Add LLM/DB Provider"]
        NL_MCP["Update MCP Server"]
    end

    subgraph "Code_Entity_Space"
        CE_GraphitiCore["graphiti_core/graphiti.py"]
        CE_Drivers["graphiti_core/driver/"]
        CE_LLMClients["graphiti_core/llm_client/"]
        CE_Models["graphiti_core/models/"]
        CE_MCP["mcp_server/main.py"]
        CE_Pyproject["pyproject.toml"]
    end

    subgraph "Validation_and_CI"
        CI_Ruff["Ruff (Lint/Format)"]
        CI_Pyright["Pyright (Types)"]
        CI_Pytest["Pytest (Tests)"]
        CI_Makefile["Makefile (Check)"]
    end

    NL_Bug --> CE_GraphitiCore
    NL_Feature --> CE_GraphitiCore
    NL_Provider --> CE_Drivers
    NL_Provider --> CE_LLMClients
    NL_Provider --> CE_Models
    NL_MCP --> CE_MCP
    NL_Provider --> CE_Pyproject

    CE_GraphitiCore & CE_Drivers & CE_LLMClients & CE_Models & CE_MCP --> CI_Ruff
    CE_GraphitiCore & CE_Drivers & CE_LLMClients & CE_Models & CE_MCP --> CI_Pyright
    CE_GraphitiCore & CE_Drivers & CE_LLMClients & CE_Models & CE_MCP --> CI_Pytest

    CI_Ruff & CI_Pyright & CI_Pytest --> CI_Makefile
```

Sources: [CONTRIBUTING.md:153-165](), [AGENTS.md:4-4]()

## Code Quality Tools

Graphiti uses several tools to maintain code quality and consistency across the codebase. Code uses 4-space indentation, 100-character lines, and prefers single quotes [AGENTS.md:16-16]().

| Tool | Purpose | Make Command |
|------|---------|--------------|
| `Ruff` | Linting and formatting (import sorting) | `make format`, `make lint` [AGENTS.md:8-9]() |
| `Pyright` | Static type checking | `make lint` [AGENTS.md:9-9]() |
| `Pytest` | Unit and integration testing | `make test` [AGENTS.md:10-10]() |

### Available Make Commands

The root `Makefile` provides the following targets:
- `make install`: Syncs dependencies with `uv` [AGENTS.md:7-7]().
- `make format`: Fixes imports and formats code using `ruff` [AGENTS.md:8-8]().
- `make lint`: Runs `ruff check` and `pyright` type checks [AGENTS.md:9-9]().
- `make test`: Runs unit tests only, excluding integration tests [AGENTS.md:10-10]().
- `make check`: Runs `format`, `lint`, and `test` in sequence [AGENTS.md:11-11]().

Sources: [AGENTS.md:7-14]()

## Testing Framework Overview

Graphiti uses `pytest` for testing. The suite is divided into unit tests and integration tests (marked with the `_int` suffix) [AGENTS.md:19-19]().

### Test Organization
- **Unit Tests**: Test logic in isolation. Run via `make test` [AGENTS.md:10-10]().
- **Integration Tests**: Require active database connections. Files are named `test_*_int.py` [AGENTS.md:19-19]().
- **Database CI**: The CI environment runs Neo4j and FalkorDB using Docker for integration flows [.github/workflows/unit_tests.yml:75-80]().

Sources: [AGENTS.md:18-20](), [.github/workflows/unit_tests.yml:31-50]()

## Automated Workflows

### PR Triage
The repository uses an automated triage system to prioritize contributions. Bug fixes to existing functionality receive the highest priority [CONTRIBUTING.md:39-41](). PRs submitted without a required RFC for new features will be tagged with `needs-rfc` and held from review [CONTRIBUTING.md:54-55]().

### CI/CD Pipelines
The project uses GitHub Actions for:
- **Linting**: Runs Ruff and formatting checks [.github/workflows/unit_tests.yml:14-14]().
- **Type Checking**: Runs Pyright for `graphiti_core` and `graph-service` [.github/workflows/typecheck.yml:33-46]().
- **Unit Tests**: Executes tests with external dependencies disabled [.github/workflows/unit_tests.yml:31-49]().
- **Releases**: Automated PyPI publishing when tags are pushed [.github/workflows/release-graphiti-core.yml:1-46]().

Sources: [CONTRIBUTING.md:39-56](), [.github/workflows/unit_tests.yml:1-116](), [.github/workflows/typecheck.yml:1-47]()

## Third-Party Integration Development

When adding integrations for LLM providers, embedders, or database drivers, follow the optional dependency pattern to keep the core library lightweight.

### Integration Pattern

Graphiti uses a `TYPE_CHECKING` pattern with try-except blocks to handle optional dependencies at runtime [CONTRIBUTING.md:167-183]().

```mermaid
graph TD
    subgraph "Optional_Dependency_Pattern"
        Import["from typing import TYPE_CHECKING"]
        Check{"if TYPE_CHECKING?"}
        Static["Static Type Import"]
        Runtime["Runtime try-except Import"]
        Error["Raise ImportError with pip instructions"]
    end

    Import --> Check
    Check -- "Yes" --> Static
    Check -- "No" --> Runtime
    Runtime -- "Fail" --> Error
```

### Module Organization
- **LLM Clients**: `graphiti_core/llm_client/` [AGENTS.md:4-4]()
- **Drivers**: `graphiti_core/driver/` [AGENTS.md:4-4]()
- **Deduplication Helpers**: `graphiti_core/utils/maintenance/dedup_helpers.py` [graphiti_core/utils/maintenance/dedup_helpers.py:1-203]()

Sources: [CONTRIBUTING.md:148-183](), [AGENTS.md:4-4]()

## Pull Request Guidelines

### Requirements
- **RFC Required**: Mandatory for new features, new drivers, or PRs > 500 LOC [CONTRIBUTING.md:43-53]().
- **Formatting**: Code must be formatted with `make format` [CONTRIBUTING.md:104-107]().
- **Linting**: Must pass `make lint` (Ruff + Pyright) [CONTRIBUTING.md:108-111]().
- **Tests**: All tests must pass [CONTRIBUTING.md:100-103]().
- **Commit Messages**: Use imperative, present-tense summaries (e.g., `add async cache invalidation`) [AGENTS.md:22-22]().
- **CLA**: Contributors must sign the Contributor License Agreement [signatures/version1/cla.json:1-28548]().

Sources: [CONTRIBUTING.md:39-56](), [CONTRIBUTING.md:92-131](), [AGENTS.md:21-23]()

---

