<!-- source: DeepWiki mcp.deepwiki.com · repo strukto-ai/mirage · page 8 Development & Contributing · fetched 2026-11-16 -->

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/test_cli.yml](.github/workflows/test_cli.yml)
- [.github/workflows/test_install.yml](.github/workflows/test_install.yml)
- [.github/workflows/test_integ.yml](.github/workflows/test_integ.yml)
- [.github/workflows/test_python.yml](.github/workflows/test_python.yml)
- [.github/workflows/test_typescript.yml](.github/workflows/test_typescript.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [integ/fixtures/wc/width.json](integ/fixtures/wc/width.json)
- [integ/runners/tools/check_case_targets.py](integ/runners/tools/check_case_targets.py)
- [integ/runners/tools/gate_selftest.py](integ/runners/tools/gate_selftest.py)
- [integ/server/langfuse_compose.yml](integ/server/langfuse_compose.yml)
- [integ/unix/wc/geometry.json](integ/unix/wc/geometry.json)
- [python/mirage/commands/builtin/generic/head.py](python/mirage/commands/builtin/generic/head.py)
- [python/mirage/commands/builtin/generic/wc.py](python/mirage/commands/builtin/generic/wc.py)
- [python/mirage/utils/generated/__init__.py](python/mirage/utils/generated/__init__.py)
- [python/mirage/utils/generated/width_data.py](python/mirage/utils/generated/width_data.py)
- [python/mirage/utils/width.py](python/mirage/utils/width.py)
- [python/tests/commands/builtin/databricks_volume/test_wc.py](python/tests/commands/builtin/databricks_volume/test_wc.py)
- [python/tests/commands/builtin/disk/test_wc.py](python/tests/commands/builtin/disk/test_wc.py)
- [python/tests/commands/builtin/generic/test_wc.py](python/tests/commands/builtin/generic/test_wc.py)
- [python/tests/runtime/python/monty/test_execution.py](python/tests/runtime/python/monty/test_execution.py)
- [python/tests/runtime/python/monty/test_runtime.py](python/tests/runtime/python/monty/test_runtime.py)
- [python/tests/utils/test_width.py](python/tests/utils/test_width.py)
- [ruff.toml](ruff.toml)
- [scripts/check_normalize_renames.py](scripts/check_normalize_renames.py)
- [scripts/gen_width_table.py](scripts/gen_width_table.py)
- [typescript/packages/browser/src/resource/registry.test.ts](typescript/packages/browser/src/resource/registry.test.ts)
- [typescript/packages/browser/src/resource/s3/config.ts](typescript/packages/browser/src/resource/s3/config.ts)
- [typescript/packages/core/src/commands/builtin/generic/head.ts](typescript/packages/core/src/commands/builtin/generic/head.ts)
- [typescript/packages/core/src/commands/builtin/generic/wc.ts](typescript/packages/core/src/commands/builtin/generic/wc.ts)
- [typescript/packages/node/src/resource/s3_aliases.test.ts](typescript/packages/node/src/resource/s3_aliases.test.ts)
- [typescript/packages/node/src/resource/state_round_trip.test.ts](typescript/packages/node/src/resource/state_round_trip.test.ts)

</details>



This section provides a high-level overview of how to set up the development environment, run tests and the integration battery, utilize pre-commit hooks, and contribute across both Python and TypeScript sides of the Mirage monorepo.

---

### Development Lifecycle Overview

Mirage is a multi-language monorepo containing both Python and TypeScript implementations of the virtual filesystem. Developers manage dependencies using `uv` for Python and `pnpm` for TypeScript. The development process revolves around maintaining parity between these implementations through consistent testing, linting, and specification validation.

The core components interact as follows:

```mermaid
graph LR
    subgraph "Python Space"
        PY_CLI["mirage.cli.main:main"]
        PY_SRV["mirage.server.daemon:app"]
        PY_WREG["mirage.server.daemon:WorkspaceRegistry"]
    end

    subgraph "TypeScript Space"
        TS_CORE["@struktoai/mirage-core"]
        TS_CLI["@struktoai/mirage-cli"]
        TS_NODE["@struktoai/mirage-node"]
    end

    subgraph "External Dependencies"
        REDIS["Redis 7 (Sidecar)"]
        MONGO["MongoDB 8"]
    end

    PY_CLI -- "FastAPI/HTTP" --> PY_SRV
    PY_SRV -- "Registry" --> PY_WREG
    TS_NODE -- "Cache/Index" --> REDIS
    PY_SRV -- "Persistence" --> MONGO
```

This mapping emphasizes the separation yet interaction of Python and TypeScript SDKs and their dependencies on shared infrastructure services such as Redis and MongoDB for caching and persistence.

**Sources:** [[python/pyproject.toml:62-63]](), [[python/mirage/server/daemon.py:1-50]](), [[.github/workflows/test_python.yml:47-66]](), [[typescript/package.json:70-78]]()

---

### Repository Layout & Tooling

The repository’s structure supports independent development of Python and TypeScript SDKs while sharing common resources like examples and documentation:

| Component          | Path         | Tooling                          |
|--------------------|--------------|---------------------------------|
| **Python SDK**     | `python/`     | `uv`, `pytest`, `mypy`, `ruff`  |
| **TypeScript SDK** | `typescript/` | `pnpm`, `vitest`, `eslint`, `prettier` |
| **Examples**       | `examples/`   | Environment-aware `.env` loading |
| **Data Fixtures**  | `data/`       | Shared binary/text files for tests |
| **Conformance**    | `conformance/`| JSON specs for command behavior |

Each SDK directory contains its own dependency and build configuration files allowing isolated environment management.

For a comprehensive overview of the monorepo structure, toolchains (uv, pnpm), workflow setups, and lint configurations, see the detailed [Repository Layout & Tooling](#8.1) page.

**Sources:** [[python/pyproject.toml:254-268]](), [[typescript/package.json:6-17]](), [[.github/workflows/pre-commit.yml:62-82]]()

---

### CI/CD & Code Quality

Code quality is maintained via extensive GitHub Actions workflows coupled with pre-commit hooks enforcing style and correctness across both language ecosystems:

- **Pre-commit Hooks:** The pre-commit CI job runs all hooks using the `uv` environment, covering Python formatting (YAPF), import sorting (isort), linting (ruff), YAML/JSON checks, and TypeScript formatting and linting scripts [[.github/workflows/pre-commit.yml:23-90]]().

- **Parity and Drift Checks:** Scripts generate and compare width tables, spec files, and layout parity to ensure Python and TypeScript implementations remain aligned [[.github/workflows/pre-commit.yml:83-112]]().

- **CLI Exit Code Propagation Tests:** Specialized smoke tests validate shell behavior, `pipefail`, job background wait, and exit code consistency via the Mirage CLI [[.github/workflows/test_cli.yml:116-180]]().

- **Command Limits Validation:** CI verifies configured per-mount command limits such as maximum lines and truncation behaviors to ensure resource constraints are respected [[.github/workflows/test_cli.yml:197-214]]().

Overall, the workflows handle installation, testing, linting, and coverage across Python and TypeScript, relying on Redis and MongoDB test services.

For complete details on GitHub workflows, reusable actions, caching strategies, and gate scripts, see [CI/CD & Code Quality](#8.2).

**Sources:** [[.github/workflows/pre-commit.yml:1-101]](), [[.github/workflows/test_cli.yml:1-220]]()

---

### Testing Strategy

Testing ensures functional parity and correctness between language implementations. The CI runs:

```mermaid
graph TD
    subgraph "Verification Pipeline"
        direction TB
        V1["uv sync --all-extras"] --> V2["pnpm install && build"]
        V2 --> V3["pytest (python/tests)"]
        V2 --> V4["pnpm test (typescript/packages)"]
        V3 --> V5["check_example.py (Python Truth)"]
        V4 --> V6["check_example.py (TypeScript Truth)"]
    end

    subgraph "Services"
        S1["redis:7"]
        S2["mongo:8"]
    end

    V3 -.-> S1
    V3 -.-> S2
    V4 -.-> S1
```

- **Unit Tests:** Cover individual components, utilities, and resources [[typescript/packages/node/package.json:50-50]]().

- **Golden-file Integration Tests:** Output from tests is compared against committed "truth" files in `integ/truth` for both Python and TypeScript variants [[.github/workflows/test_python.yml:108-136]](), [[.github/workflows/test_typescript.yml:99-140]]().

- **Python-FS Shim Tests:** Specific tests validate the WASM-bridged Python filesystem in the TypeScript environment [[.github/workflows/test_typescript.yml:143-171]]().

- **Import Isolation:** Tests confirm agent-related optional dependencies do not cause unwanted transitive imports, enforcing strict dependency boundaries [[.github/workflows/test_python.yml:130-188]]().

Run targeted test suites or individual tests for efficient iteration and debugging.

For additional information on test layout, suite composition, the tests-mirror-sources rule, and executing targeted runs, see [Testing Strategy](#8.3).

**Sources:** [[.github/workflows/test_python.yml:135-190]](), [[.github/workflows/test_typescript.yml:126-160]]()

---

### Integration Battery (integ/)

The integration battery is a key cross-language test corpus defined declaratively in JSON. It exercises Mirage’s shell, resources, sessions, and runtime facets, running across Python and TypeScript implementations to ensure end-to-end consistency.

- **Cross-language Suites:** Structured bash/unix/crossmount tests exercise resource layers, mounts, and session runtimes [[.github/workflows/test_integ.yml:6-130]]().

- **Mock Provider Servers:** The battery includes mock SaaS and API servers simulating GitHub, Google Workspace, Slack, Notion, Dropbox, and others, with Prisma schemas and fixtures for state [[integ/server/langfuse_compose.yml:1-128]]().

- **Spec & Conformance Gates:** Strict checks enforce command and resource spec parity, detect drift, and validate alignment with GNU tool behaviors [[integ/runners/tools/gate_selftest.py:10-201]]().

Both Python and TypeScript runners operate the battery, validating the shared JSON targets and exception files, ensuring parity at behavioral and API contract levels.

For a thorough guide to the integration battery, mock servers, and parity gates, see [Integration Battery (integ/)](#8.4).

**Sources:** [[.github/workflows/test_integ.yml:1-130]](), [[integ/server/langfuse_compose.yml:1-128]](), [[integ/runners/tools/gate_selftest.py:1-201]]()

---

### Pre-commit Hooks Usage

Pre-commit hooks automate code style checks, linting, formatting, and spec validation, helping maintain consistent hygiene across the Python and TypeScript environments.

- The project uses `.pre-commit-config.yaml` to configure hooks including Python YAPF, isort, ruff, mypy checks, and hooks for managing TypeScript formatting and linting in `typescript/scripts/precommit-run.sh` [[.pre-commit-config.yaml:1-172]]().

- The hooks also check for code and spec drift and execute parity checks between language implementations.

- Developers should run `pre-commit run --all-files` manually or automatically before commits.

Comprehensive pre-commit configuration and CI integration reinforce quality gates in the development cycle.

---

### Contributing Code

Contributions require managing both sides of the monorepo:

- **Python Development:** Use `uv` to manage Python virtual environments and dependencies; tests and builds are done within the `python/` folder [[.github/workflows/test_python.yml:70-135]]().

- **TypeScript Development:** Use `pnpm` to install dependencies, run builds, tests, and generate Prisma clients for integration testing [[.github/workflows/test_typescript.yml:60-110]]().

- **Parity:** Ensure new built-in commands, resources, or CLI features have implementations tested and passing in both Python and TypeScript via the integration battery.

- **Change Management:** For TypeScript packages, use `@changesets/cli` to manage versions and changelogs [[typescript/package.json:14-15]]().

- **Extras & Optional Dependencies:** When adding optional dependencies on new providers or features, update Python extras in `pyproject.toml` and TypeScript peerDependencies accordingly [[python/pyproject.toml:79-174]](), [[typescript/packages/node/package.json:66-79]]().

For in-depth workflow, SDK contribution standards, and command/resource implementation guidance, see the related child pages.

---

### Bridging Natural Language Space and Code Entities

Below diagrams illustrate how system components and concepts from the natural language domain relate to code entities within the Mirage codebase.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NL_User["User / Developer"]
        NL_Testing["Testing & Validation"]
        NL_Integration["Integration Battery"]
        NL_CLI["Command Line Interface"]
    end

    subgraph "Code Entity Space — Python"
        PY_CLI["python/mirage/cli/main.py"]
        PY_SERVER["python/mirage/server/daemon.py"]
        PY_TESTS["python/tests/"]
        PY_RUNNERS["integ/runners/python/main.py"]
    end

    subgraph "Code Entity Space — TypeScript"
        TS_CORE["typescript/packages/core/src/"]
        TS_CLI["typescript/packages/cli/src/"]
        TS_TESTS["typescript/tests/"]
        TS_RUNNERS["integ/runners/node/main.ts"]
    end

    NL_User --> PY_CLI
    NL_User --> TS_CLI
    NL_Testing --> PY_TESTS
    NL_Testing --> TS_TESTS
    NL_Integration --> PY_RUNNERS
    NL_Integration --> TS_RUNNERS
    NL_CLI --> PY_SERVER
    NL_CLI --> TS_CLI
```

```mermaid
flowchart LR
    subgraph "Monorepo SDKs"
        PY_SDK["python/ — Mirage Python SDK"]
        TS_SDK["typescript/packages/core — Mirage TypeScript Core"]
        TS_NODE["typescript/packages/node — Node-specific resources"]
        TS_AGENT["typescript/packages/agents — Agent integrations"]
    end

    subgraph "Tooling & Infrastructure"
        UV["uv (Python environment)"]
        PNPM["pnpm (TypeScript environment)"]
        REDIS["Redis Service (Cache)"]
        MONGO["MongoDB Service (Persistence)"]
    end

    PY_SDK -- "Dependency & Runtime" --> UV
    TS_SDK -- "Dependency & Build" --> PNPM
    TS_NODE -- "Cache Client" --> REDIS
    PY_SDK -- "Cache Client" --> REDIS
    PY_SDK -- "DB Persistence" --> MONGO
```

---

### Summary

Mirage development involves coordinated efforts across Python and TypeScript SDKs using respective environment managers (`uv` and `pnpm`). The repository structure supports clean separation with shared fixtures, examples, and specs.

High code quality is enforced through:

- Pre-commit hooks,
- Rigorous CI with unit, integration, and parity tests,
- Cross-language integration battery with mock servers,
- Automated spec and layout drift validation.

Contributions should maintain the cross-language parity and pass all gates before merging. For detailed instructions on each aspect, please refer to the corresponding child pages:

- [Repository Layout & Tooling](#8.1)
- [CI/CD & Code Quality](#8.2)
- [Testing Strategy](#8.3)
- [Integration Battery (integ/)](#8.4)

**Sources:**  
[[.github/workflows/pre-commit.yml:1-101]](), [[.github/workflows/test_cli.yml:1-220]](), [[.github/workflows/test_python.yml:1-190]](), [[.github/workflows/test_typescript.yml:1-185]](), [[.github/workflows/test_integ.yml:1-130]](), [[integ/runners/tools/gate_selftest.py:1-201]](), [[integ/server/langfuse_compose.yml:1-128]](), [[python/pyproject.toml:79-174]](), [[typescript/package.json:14-15]](), [[typescript/packages/node/package.json:66-79]]()

---

