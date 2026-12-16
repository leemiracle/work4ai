<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-harness · page 13 Dependency Management · fetched 2026-11-25 -->

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/agents/docs-parity-reviewer.md](.agents/agents/docs-parity-reviewer.md)
- [.coderabbit.yaml](.coderabbit.yaml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/compat-test.yml](.github/workflows/compat-test.yml)
- [.github/workflows/dependency-approval.yml](.github/workflows/dependency-approval.yml)
- [.macroscope/correctness/ci-trust.md](.macroscope/correctness/ci-trust.md)
- [.macroscope/correctness/docs-examples.md](.macroscope/correctness/docs-examples.md)
- [.macroscope/correctness/external-effects.md](.macroscope/correctness/external-effects.md)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [pydantic_ai_harness/__init__.py](pydantic_ai_harness/__init__.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_docs_parity.py](tests/test_docs_parity.py)
- [uv.lock](uv.lock)
- [uv.toml](uv.toml)

</details>



This page outlines how dependencies are managed in the `pydantic-ai-harness` repository. The project adopts a modern Python tooling stack centered around `uv` to ensure reproducible builds, fast installation, and strict control over the dependency graph.

## Package Management with uv

The harness uses `uv` as the sole package manager for all development and release workflows [pyproject.toml:1-3](). It manages the virtual environment, resolves dependencies into a deterministic `uv.lock` file, and handles dynamic versioning during the build process.

### Lockfile and Reproducibility
The `uv.lock` file is committed to the repository to ensure that every developer and CI runner uses the exact same versions of all transitive dependencies [uv.lock:1-5]().

*   **CI Enforcement**: In GitHub Actions, the project uses `UV_LOCKED` (or equivalent flags) to ensure that the CI environment does not deviate from the lockfile.
*   **Dynamic Versioning**: The project uses `uv-dynamic-versioning` with `hatchling` to derive version strings from Git tags, following PEP 440 standards [pyproject.toml:1-3, 148-154]().

Sources: [pyproject.toml:1-3, 148-154](), [uv.lock:1-5]()

## Core-and-Extras Pattern

The dependency structure is designed to keep the core installation lightweight while providing opt-in support for specific capabilities. This is achieved through a "core-and-extras" pattern, where a minimal set of core dependencies is always installed, and additional dependencies are grouped into optional extras.

### Dependency Groups
The project defines dependencies in `pyproject.toml` under `dependencies` for the core package and `project.optional-dependencies` for extras. Development and linting dependencies are grouped under `dependency-groups`.

| Group | Purpose | Key Packages |
|---|---|---|
| **Core** | Minimal runtime for the harness | `genai-prices`, `httpx`, `json-repair`, `pydantic-ai-slim` [pyproject.toml:31-34]() |
| **Optional Extras** | Per-capability dependencies | `pydantic-monty`, `modal`, `exa-py`, `youdotcom`, `pymongo`, `pyyaml`, `playwright`, `stackone-defender` [pyproject.toml:47-114]() |
| **Dev/Lint** | Tooling for contributors | `pytest`, `anyio`, `ruff`, `pyright` [pyproject.toml:122-146]() |

### System Integration Map
The following diagram illustrates how the "Natural Language" requirements for specific features map to "Code Entities" (extras and packages).

**Dependency Mapping Diagram**
```mermaid
graph TD
    subgraph "Natural Language Requirements"
        R1["'I want to run Python code'"]
        R2["'I need web research with Exa'"]
        R3["'I need browser automation'"]
        R4["'I need to store memory in MongoDB'"]
        R5["'I need to use skills'"]
    end

    subgraph "Code Entity Space (pyproject.toml)"
        E1["extra: code-mode"]
        E2["extra: exa"]
        E3["extra: playwright"]
        E4["extra: mongodb"]
        E5["extra: skills"]
    end

    subgraph "Third-Party Packages"
        P1["pydantic-monty"]
        P2["exa-py"]
        P3["playwright"]
        P4["pymongo"]
        P5["pyyaml"]
    end

    R1 --> E1
    R2 --> E2
    R3 --> E3
    R4 --> E4
    R5 --> E5

    E1 --> P1
    E2 --> P2
    E3 --> P3
    E4 --> P4
    E5 --> P5
```
Sources: [pyproject.toml:47-114]()

## Lowest-Direct Floor Testing

The project employs "lowest-direct" floor testing to ensure compatibility with the oldest supported versions of direct dependencies. This helps catch potential issues where a new feature or bug fix in a dependency might break compatibility with older versions. The `compat-test.yml` workflow in CI is designed to test the harness against specific `pydantic-ai` references, ensuring that dependency floors are respected and that the harness remains compatible with the `pydantic-ai-slim` base [github/workflows/compat-test.yml:81-97]().

## Security and Gating

Maintaining a secure and stable dependency tree is critical. The project implements mechanisms to gate changes to dependency files.

### Dependency Change Gating
A specialized GitHub Action, `dependency-approval.yml`, ensures that changes to `pyproject.toml` or `uv.lock` require explicit maintainer approval. This prevents unauthorized or accidental modifications to the dependency graph [github/workflows/dependency-approval.yml:1-118](). If these files are changed, a `dependencies:approved` label must be added by a maintainer for the PR to pass [github/workflows/dependency-approval.yml:98-100]().

### Contributor Checklist
The PR template explicitly requires that `pyproject.toml` and `uv.lock` are either unchanged or have the `dependencies:approved` label applied by a maintainer [github/PULL_REQUEST_TEMPLATE.md:23]().

## Key Third-Party Integrations

The harness relies on several key libraries to provide its core capabilities:

*   **pydantic-ai-slim**: The foundational framework for agent logic and tool calling [pyproject.toml:34]().
*   **pydantic-monty**: Provides the "Monty" sandbox used by `CodeMode` to execute Python code safely [pyproject.toml:49]().
*   **genai-prices**: Used for pricing calculations related to LLM usage [pyproject.toml:31]().
*   **anyio**: Used in the test suite to ensure robust asynchronous execution across different event loops [pyproject.toml:129]().
*   **logfire**: Used for high-fidelity observability and tracing of agent runs [pyproject.toml:66, 132]().

**Integration Architecture**
```mermaid
graph LR
    subgraph "Pydantic AI Harness"
        HC[("pydantic-ai-harness")]
    end

    subgraph "Core Dependencies"
        PAIS[("pydantic-ai-slim")]
        GP[("genai-prices")]
        HTTPX[("httpx")]
        JR[("json-repair")]
    end

    subgraph "Optional Dependencies (Examples)"
        PM[("pydantic-monty")]
        MODAL[("modal")]
        EXAPY[("exa-py")]
        PYMONGO[("pymongo")]
        PLAYWRIGHT[("playwright")]
        LF[("logfire")]
    end

    HC --> PAIS
    HC --> GP
    HC --> HTTPX
    HC --> JR

    HC -.->|"code-mode"| PM
    HC -.->|"modal"| MODAL
    HC -.->|"exa"| EXAPY
    HC -.->|"mongodb"| PYMONGO
    HC -.->|"playwright"| PLAYWRIGHT
    HC -.->|"logfire"| LF
```
Sources: [pyproject.toml:31-34, 47-114]()

## Detailed Documentation

For more specific information on how these dependencies are utilized within the codebase, refer to the following child pages:

*   [Core Dependencies](#13.1) — The base runtime dependencies: pydantic-ai-slim, pydantic-graph, genai-prices, anyio, and pydantic-monty for code mode; version floors and the base-import smoke test that keeps the base install lean.
*   [Optional Extras by Capability](#13.2) — Catalog of optional extras and which capability each unlocks (code-mode, temporal, dbos, modal, exa, youdotcom, mongodb, skills, browser-use, playwright, stackone, prompt-injection-defender, acp, aws-lambda, logfire, coder, researcher, cli, provider pass-throughs), and when to install each.

Sources: [pyproject.toml:1-200](), [uv.lock:1-115](), [.github/workflows/compat-test.yml:1-143](), [.github/workflows/dependency-approval.yml:1-117](), [.github/PULL_REQUEST_TEMPLATE.md:23]()

---

