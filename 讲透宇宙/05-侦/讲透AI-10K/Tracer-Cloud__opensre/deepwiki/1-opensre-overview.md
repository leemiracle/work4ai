<!-- source: DeepWiki mcp.deepwiki.com · repo Tracer-Cloud/opensre · page 1 OpenSRE Overview · fetched 2026-11-19 -->

# OpenSRE Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/test_scope_rules.py](.github/ci/test_scope_rules.py)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CI.md](CI.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [SETUP.md](SETUP.md)
- [core/agent_harness/turns/transcript_compaction.py](core/agent_harness/turns/transcript_compaction.py)
- [core/state/README.md](core/state/README.md)
- [core/state/__init__.py](core/state/__init__.py)
- [core/state/agent_state.py](core/state/agent_state.py)
- [core/state/transcript_window.py](core/state/transcript_window.py)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [docs/good-first-issues/README.md](docs/good-first-issues/README.md)
- [infrastructure/deployment/packaging/sync_release_version.py](infrastructure/deployment/packaging/sync_release_version.py)
- [mypy.ini](mypy.ini)
- [pyproject.toml](pyproject.toml)
- [pytest.ini](pytest.ini)
- [ruff.toml](ruff.toml)
- [tests/README.md](tests/README.md)
- [tests/core/agent/orchestration/test_conversation_window.py](tests/core/agent/orchestration/test_conversation_window.py)
- [tests/core/agent/test_turn_snapshot_runtime_request.py](tests/core/agent/test_turn_snapshot_runtime_request.py)
- [tests/core/agent_harness/turns/test_transcript_compaction.py](tests/core/agent_harness/turns/test_transcript_compaction.py)
- [tests/core/state/test_agent_state.py](tests/core/state/test_agent_state.py)
- [tests/packaging/test_sync_release_version.py](tests/packaging/test_sync_release_version.py)
- [tests/quality/test_pytest_duplicate_module_collection.py](tests/quality/test_pytest_duplicate_module_collection.py)
- [tests/shared/test_surface_border.py](tests/shared/test_surface_border.py)
- [uv.lock](uv.lock)

</details>



OpenSRE is an open-source framework and execution environment designed to build, train, and evaluate AI Site Reliability Engineering (SRE) agents [README.md:7-9](). Its primary purpose is to automate production incident investigation, perform automated Root Cause Analysis (RCA), repair CI pipelines, and execute operational workflows by connecting to fragmented enterprise toolchains (logs, metrics, traces, runbooks, and CI platforms) [README.md:9](), [pyproject.toml:8]().

---

## Package Tier Architecture

OpenSRE enforces a strict architectural layering across its source packages to maintain clean separation of concerns and prevent circular dependencies between high-level surfaces and core logic [pyproject.toml:150-161]()/. The dependency hierarchy flows unidirectionally:

1. **`config/`** — Static constants, environment wrappers, account models, and global settings [pyproject.toml:153]().
2. **`core/` & `infrastructure/`** — Agent harness, ReAct loop orchestration, LLM client abstractions, prompt templates, analytics, and sandboxed execution [pyproject.toml:154-156]().
3. **`tools/` & `integrations/`** — Tool registry, discovery mechanisms, vendor integrations (Grafana, Datadog, AWS, GitHub), and external client bindings [pyproject.toml:157]().
4. **`bootstrap/`** — System startup initialization tables, dependency injection, and wiring (`BootStep`) [pyproject.toml:152]().
5. **`surfaces/` & `gateway/`** — Entrypoints, Click CLI commands, prompt_toolkit interactive shell (REPL), FastAPI web app, and messaging protocol transports (Slack, Telegram, Discord) [pyproject.toml:155-158]().

### Natural Language Space to Code Entity Mapping: Entrypoints

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["'opensre ask checkout latency'"]
        NL2["'opensre onboard'"]
        NL3["'opensre gateway'"]
    end

    subgraph "Code Entity Space"
        E1["surfaces.entrypoint:main"]
        C1["surfaces.cli.commands.ask:ask"]
        C2["surfaces.cli.wizard:onboard"]
        G1["gateway.web.webapp:app"]
    end

    NL1 --> E1
    NL2 --> E1
    NL3 --> E1
    E1 --> C1
    E1 --> C2
    E1 --> G1
```
Sources: [pyproject.toml:89-91](), [README.md:139-143]()

---

## Subsystem Interaction Topology

The framework binds user intents from various surfaces into the core runtime engine, executing turns through the tool registry and resolving configurations.

```mermaid
graph LR
    subgraph "Surfaces & Gateway Tier"
        S1["surfaces.entrypoint:main"]
        S2["surfaces.interactive_shell"]
        S3["gateway.transports"]
    end

    subgraph "Bootstrap & Core Tier"
        B1["bootstrap.BootStep"]
        C1["core.agent.react_loop"]
        C2["core.llm.AgentLLMClient"]
    end

    subgraph "Tools & Integrations Tier"
        T1["tools.registry:RegisteredTool"]
        I1["integrations.registry"]
    end

    subgraph "Configuration Tier"
        CF["config.constants"]
    end

    S1 --> B1
    S2 --> C1
    S3 --> C1
    B1 --> C1
    C1 --> C2
    C1 --> T1
    T1 --> I1
    I1 --> CF
```
Sources: [pyproject.toml:16-30](), [Makefile:42-46]()

---

## Child Sections & Detailed Navigation

For deep technical specifications, implementation details, and contributor guidelines, refer to the child pages:

- **[Getting Started & Setup](#1.1)** — Installation guides (`install.sh` / `install.ps1`), `uv` workflow, Makefile targets, and first-run onboard wizard [README.md:54-80](), [SETUP.md:1-60]().
- **[Project Structure & Conventions](#1.2)** — Package tier rules, import boundaries (`.importlinter.strict`), code style (`ruff`, `mypy`), and contributor guidelines [AGENTS.md:80-110](), [CONTRIBUTING.md:37-50]().
- **[Bootstrap, Entrypoints & Process Profiles](#1.3)** — Process initialization via `surfaces.entrypoint:main()`, `BootStep` tables, dependency wiring in `adapters.py`, and CLI vs. gateway process profiles [pyproject.toml:89-91]().

Sources: [README.md:1-179](), [pyproject.toml:1-165](), [AGENTS.md:1-130]()

---

