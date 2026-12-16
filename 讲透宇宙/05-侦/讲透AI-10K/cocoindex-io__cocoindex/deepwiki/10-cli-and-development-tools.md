<!-- source: DeepWiki mcp.deepwiki.com · repo cocoindex-io/cocoindex · page 10 CLI and Development Tools · fetched 2026-11-19 -->

# CLI and Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/cli.mdx](docs/src/content/docs/cli.mdx)
- [python/cocoindex/__init__.py](python/cocoindex/__init__.py)
- [python/cocoindex/_internal/inspect_api.py](python/cocoindex/_internal/inspect_api.py)
- [python/cocoindex/cli.py](python/cocoindex/cli.py)
- [python/tests/cli/test_cli.py](python/tests/cli/test_cli.py)
- [rust/py/src/inspect.rs](rust/py/src/inspect.rs)

</details>



This page provides an overview of CocoIndex's command-line interface, search APIs, development environment, agent tooling, benchmarking suites, and testing infrastructure. The CLI and associated developer utilities bridge the gap between Python-defined data pipelines and the underlying Rust execution engine.

For detailed command references, see [Command Line Interface](#10.1). For search integration, see [Query Handlers and Search APIs](#10.2). For local environment setup, see [Development Environment Setup](#10.3). For AI coding agent integration, see [Agent Tooling and Skills](#10.4). For performance evaluation, see [Benchmarks](#10.5). For testing layouts, see [Testing Infrastructure](#10.6).

## CLI Architecture and Operations

The CocoIndex CLI is implemented using `click` in [python/cocoindex/cli.py](), providing a unified entry point for interacting with the core engine, managing the LMDB state, and controlling the lifecycle of indexing applications.

```mermaid
graph TB
    subgraph "Python CLI [python/cocoindex/cli.py]"
        CLI["cocoindex CLI"]
        LoadEnv["load_dotenv()"]
        AppSpec["_parse_app_target()"]
        Loader["load_user_app()"]
        Wrapper["_run_async_cmd()"]
    end

    subgraph "Rust Core [_internal.core]"
        ResetCancel["_core.reset_global_cancellation()"]
        CancelAll["_core.cancel_all()"]
    end

    CLI --> LoadEnv
    LoadEnv --> AppSpec
    AppSpec --> Loader
    Loader --> Wrapper
    Wrapper --> ResetCancel
    Wrapper -- "SIGINT (Ctrl+C)" --> CancelAll
```

Sources: [python/cocoindex/cli.py:41-93](), [python/cocoindex/cli.py:109-155]()

The CLI supports app specifiers in the format `module_or_path[:app_name[@env_name]]` [python/cocoindex/cli.py:109-118]() and provides core lifecycle commands: `init`, `ls`, `show`, `update` (including `--live`, `--reset`, `--full-reprocess`, `--preview`), and `drop` [docs/src/content/docs/cli.mdx:55-197](). For complete details, see [Command Line Interface](#10.1).

Sources: [python/cocoindex/cli.py:109-155](), [docs/src/content/docs/cli.mdx:55-197]()

## Search APIs and Query Handlers

Beyond data ingestion and transformation, CocoIndex supports exposing search and query interfaces over indexed target data. Query handlers allow developers to implement custom search endpoints (such as vector similarity search or keyword lookup) that integrate cleanly with application frontends.

For implementation patterns, `QueryOutput`, and query handler protocols, see [Query Handlers and Search APIs](#10.2).

Sources: [python/cocoindex/_internal/inspect_api.py:1-172]()

## Development Environment and Developer Tooling

Local development combines Python dependency management via `uv` with Rust extension compilation via `maturin`. Automated quality checks are enforced through pre-commit hooks and testing scripts.

```mermaid
graph LR
    subgraph "Development Stack"
        UV["uv package manager"]
        Maturin["maturin develop"]
        Precommit["pre-commit / prek"]
        CargoTest["dev/run_cargo_test.sh"]
    end

    UV --> Maturin
    Maturin --> Precommit
    Precommit --> CargoTest
```

Sources: [.pre-commit-config.yaml:1-122](), [dev/run_cargo_test.sh:1-76]()

For step-by-step instructions on setting up the local environment, Docker Compose services, and running examples, see [Development Environment Setup](#10.3).

Sources: [.pre-commit-config.yaml:1-122](), [dev/run_cargo_test.sh:1-76]()

## Agent Tooling, Benchmarks, and Testing

CocoIndex includes specialized tooling for AI coding assistants, performance regression suites, and comprehensive testing frameworks across the hybrid codebase:
- **Agent Integration**: Conventions and playbooks in `dev/agent-skills/`, `.claude` hooks, and symlinks for AI coding assistants [python/tests/cli/test_cli.py:1-69](). For details, see [Agent Tooling and Skills](#10.4).
- **Benchmarks**: Performance suites in `benchmarks/` covering file summarization, entity resolution, and state store read operations [python/tests/cli/test_cli.py:1-69](). For details, see [Benchmarks](#10.5).
- **Testing Infrastructure**: Organized test suites in `python/tests/` (core, connectors, ops, cli, internal, resources) and Rust integration tests [python/tests/cli/test_cli.py:1-1064](). For details, see [Testing Infrastructure](#10.6).

Sources: [python/tests/cli/test_cli.py:1-69]()

---

