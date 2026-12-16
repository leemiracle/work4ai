# Page: OpenSRE Overview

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

# Page: Getting Started & Setup

# Getting Started & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/test_scope_rules.py](.github/ci/test_scope_rules.py)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/runner-provenance.yml](.github/workflows/runner-provenance.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CI.md](CI.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [SETUP.md](SETUP.md)
- [docs/agents.md](docs/agents.md)
- [docs/good-first-issues/README.md](docs/good-first-issues/README.md)
- [infrastructure/analytics/install.py](infrastructure/analytics/install.py)
- [infrastructure/analytics/install_state.py](infrastructure/analytics/install_state.py)
- [infrastructure/deployment/packaging/sync_release_version.py](infrastructure/deployment/packaging/sync_release_version.py)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [mypy.ini](mypy.ini)
- [pyproject.toml](pyproject.toml)
- [pytest.ini](pytest.ini)
- [ruff.toml](ruff.toml)
- [surfaces/cli/commands/onboard.py](surfaces/cli/commands/onboard.py)
- [surfaces/cli/host.py](surfaces/cli/host.py)
- [surfaces/entrypoint.py](surfaces/entrypoint.py)
- [surfaces/interactive_shell/__init__.py](surfaces/interactive_shell/__init__.py)
- [tests/cli/test_ask_file_input.py](tests/cli/test_ask_file_input.py)
- [tests/cli/test_install_matrix.py](tests/cli/test_install_matrix.py)
- [tests/cli/test_install_ps1_progress.py](tests/cli/test_install_ps1_progress.py)
- [tests/cli/test_install_readme.py](tests/cli/test_install_readme.py)
- [tests/cli/test_install_sh_path.py](tests/cli/test_install_sh_path.py)
- [tests/cli/test_install_sh_resolution.py](tests/cli/test_install_sh_resolution.py)
- [tests/cli/test_onboard_command.py](tests/cli/test_onboard_command.py)
- [tests/cli/test_quickstart.py](tests/cli/test_quickstart.py)
- [tests/interactive_shell/runtime/test_entrypoint_integrations.py](tests/interactive_shell/runtime/test_entrypoint_integrations.py)
- [tests/packaging/test_sync_release_version.py](tests/packaging/test_sync_release_version.py)
- [tests/quality/test_pytest_duplicate_module_collection.py](tests/quality/test_pytest_duplicate_module_collection.py)
- [tests/shared/test_surface_border.py](tests/shared/test_surface_border.py)
- [tests/surfaces/test_entrypoint.py](tests/surfaces/test_entrypoint.py)
- [uv.lock](uv.lock)

</details>



This page provides a comprehensive technical overview of the installation, environment setup, onboarding wizard, and first-run experience for OpenSRE. It details the automated install scripts (shell & PowerShell), dependency management via `uv` and `pyproject.toml`, Makefile targets, `SETUP.md` requirements, the `opensre onboard` wizard entry point, and the release/binary distribution pipeline.

---

## 1. Automated Install Scripts & Channels

OpenSRE provides automated installation scripts for Unix (`install.sh`) and Windows (`install.ps1`) that fetch prebuilt binaries from GitHub Releases or rolling main builds without requiring manual Python environment configuration [install.sh:1-161]().

### Installation Channels and Flags
The install scripts support several flags to control the channel and release version:
- `--main`: Installs the rolling build published from the main branch (`main-build` tag) [install.sh:36-38]().
- `--release`: Installs the latest versioned stable release [install.sh:145]().
- `--version <version>`: Installs a specific versioned release [install.sh:146]().
- `--install-dir <path>`: Installs the binary into a custom directory (defaulting to `~/.local/bin`) [install.sh:27-30]().
- Origin tracking flags (`-lp` for landing page, `-gh` for GitHub README, `-dc` for documentation) record the install source for telemetry [install.sh:167-176]().

### Title: Installation Script Delivery & Execution Flow
```mermaid
graph TD
    User["User:curl_install"] --> CFW["CloudflareWorkerProxy"]
    CFW --> UA{"DetectUserAgent"}
    UA -->|Unix/macOS| ShScript["install.sh"]
    UA -->|Windows| PsScript["install.ps1"]
    ShScript --> ParseArgs["parse_args()"]
    PsScript --> ParseArgsWin["Parse-Parameters"]
    ParseArgs --> FetchRelease["FetchBinaryAsset"]
    ParseArgsWin --> FetchReleaseWin["FetchZipAsset"]
    FetchRelease --> InstallBin["WriteToLocalBin"]
    FetchReleaseWin --> InstallBinWin["WriteToLocalBin"]
```
Sources: [install.sh:1-221](), [install.ps1:1-100]()

---

## 2. Dependency Management & Local Environment

For developers working from a source checkout, OpenSRE utilizes `uv` for fast, locked dependency resolution tied to `pyproject.toml` and `uv.lock` [pyproject.toml:1-10](), [SETUP.md:3-8]().

### Pyproject & Dependencies
OpenSRE requires **Python 3.12+** [pyproject.toml:10](). Key dependency tiers defined in `pyproject.toml` include:
- **Core AI/Agent:** `anthropic`, `openai`, `mcp`, and `litellm` [pyproject.toml:18-21]().
- **Data Validation & Storage:** `pydantic`, `pydantic-settings`, `redis`, `clickhouse-connect`, `pymongo` [pyproject.toml:23-24, 65-68]().
- **CLI & UI:** `click`, `rich`, `questionary`, `prompt_toolkit` [pyproject.toml:47-50]().
- **Development Extras:** `dev` extra includes `pytest`, `ruff`, `mypy`, and `import-linter` [pyproject.toml:93-112]().

### Makefile Targets
Common developer workflows are codified in the `Makefile`:
- `make install`: Syncs dependencies via `uv sync --frozen --extra dev`, installs git hooks, and runs the initial telemetry setup [Makefile:42-47]().
- `make test`: Runs focused tests (`surfaces/cli` and `tests/utils`) [Makefile:103-104]().
- `make lint` and `make typecheck`: Run Ruff and Mypy checks through `.github/ci/run_checks.py` [Makefile:137-151]().
- `make build`: Builds package distributions using `python -m build` [Makefile:48-49]().

Sources: [pyproject.toml:1-120](), [Makefile:1-155](), [SETUP.md:34-69]()

---

## First-Run & Onboarding Wizard (`opensre onboard`)

When invoking `opensre` for the first time without an active session or configuration, or explicitly via `opensre onboard`, the process launches the interactive onboarding wizard [surfaces/cli/commands/onboard.py:1-40](), [README.md:129-138]().

### Wizard Architecture
The entry point is managed by Click commands registered under `surfaces/entrypoint.py` [pyproject.toml:89-90]() and implemented in `surfaces/cli/commands/onboard.py`. The wizard steps guide users through:
1. **Account Authentication / Sign-in:** Validating user credentials or tokens against the backend service.
2. **LLM Provider Configuration:** Selecting provider endpoints (Anthropic, OpenAI, LiteLLM) and persisting API keys [surfaces/cli/commands/onboard.py:45-90]().
3. **Integration Selection:** Configuring initial observability providers (Grafana, Datadog, Slack) and probing connectivity [Makefile:55-57]().
4. **Environment Synchronization:** Writing non-sensitive values to `.env` and storing secrets securely via `infrastructure` modules [infrastructure/analytics/install.py:1-31]().

Sources: [surfaces/entrypoint.py:1-50](), [surfaces/cli/commands/onboard.py:1-116](), [Makefile:52-54]()

---

## Release Pipeline & Binary Distribution

OpenSRE automates packaging, cross-platform compilation, and release publishing using GitHub Actions workflows [-.github/workflows/release.yml:1-150]().

### Release Workflow (`release.yml`)
- **Metadata Preparation:** The `prepare` job resolves the release channel (`release` vs `main`), validates git commit hashes, and computes canonical semantic versions via `infrastructure.deployment.packaging.sync_release_version` [-.github/workflows/release.yml:37-144]().
- **Verification:** Runs static linting, type checking, and CLI smoke tests before building binaries [-.github/workflows/release.yml:145-180]().
- **Binary Distribution:** Uses PyInstaller (`release-binary` extra) to bundle Python runtimes and dependencies into standalone single-directory executables for Linux (x64, ARM64), macOS (Intel, Apple Silicon), and Windows (x64) [pyproject.toml:117-119](), [-.github/workflows/release.yml:181-250]().

### Title: Natural Language to Code Entity Space: Setup & Installation
```mermaid
graph LR
    subgraph "Natural Language Space"
        NLInstall["Install CLI via Curl"]
        NLConfig["Configure Credentials"]
        NLEnv["Initialize Dev Environment"]
    end

    subgraph "Code Entity Space"
        ScriptSH["install.sh"]
        ScriptPS1["install.ps1"]
        OnboardCmd["surfaces.cli.commands.onboard"]
        MakeInstall["Makefile:install"]
        UVSync["uv.lock"]
    end

    NLInstall --> ScriptSH
    NLInstall --> ScriptPS1
    NLConfig --> OnboardCmd
    NLEnv --> MakeInstall
    MakeInstall --> UVSync
```
Sources: [install.sh:1-50](), [install.ps1:1-40](), [surfaces/cli/commands/onboard.py:1-50](), [Makefile:42-47](), [pyproject.toml:1-10]()

### Title: Natural Language to Code Entity Space: Release Pipeline
```mermaid
graph LR
    subgraph "Natural Language Space"
        NLRelease["Publish Stable Release"]
        NLVersion["Sync Release Version"]
        NLPackage["Build Standalone Binary"]
    end

    subgraph "Code Entity Space"
        Workflow["release.yml"]
        VersionSync["infrastructure.deployment.packaging.sync_release_version.py"]
        PyInstaller["pyproject.toml:release-binary"]
    end

    NLRelease --> Workflow
    NLVersion --> VersionSync
    NLPackage --> PyInstaller
```
Sources: [-.github/workflows/release.yml:1-100](), [infrastructure/deployment/packaging/sync_release_version.py:1-50](), [pyproject.toml:117-119]()

---

# Page: Project Structure & Conventions

# Project Structure & Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.importlinter.strict](.importlinter.strict)
- [core/agent_harness/AGENTS.md](core/agent_harness/AGENTS.md)
- [core/agent_harness/turns/transcript_compaction.py](core/agent_harness/turns/transcript_compaction.py)
- [core/state/README.md](core/state/README.md)
- [core/state/__init__.py](core/state/__init__.py)
- [core/state/agent_state.py](core/state/agent_state.py)
- [core/state/transcript_window.py](core/state/transcript_window.py)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [gateway/AGENTS.md](gateway/AGENTS.md)
- [gateway/README.md](gateway/README.md)
- [gateway/core/AGENTS.md](gateway/core/AGENTS.md)
- [gateway/startup.py](gateway/startup.py)
- [gateway/tests/main/test_agent_life_cycle.py](gateway/tests/main/test_agent_life_cycle.py)
- [gateway/tests/runtime/concurrency_limited_handler.py](gateway/tests/runtime/concurrency_limited_handler.py)
- [gateway/tests/runtime/test_slash_routing.py](gateway/tests/runtime/test_slash_routing.py)
- [gateway/tests/runtime/test_startup_surfaces.py](gateway/tests/runtime/test_startup_surfaces.py)
- [gateway/tests/runtime/test_transport_registry.py](gateway/tests/runtime/test_transport_registry.py)
- [gateway/tests/test_main.py](gateway/tests/test_main.py)
- [gateway/tests/test_package_borders.py](gateway/tests/test_package_borders.py)
- [gateway/transports/AGENTS.md](gateway/transports/AGENTS.md)
- [gateway/transports/startup.py](gateway/transports/startup.py)
- [gateway/web/AGENTS.md](gateway/web/AGENTS.md)
- [integrations/_verifiers_loader.py](integrations/_verifiers_loader.py)
- [integrations/gitlab/__init__.py](integrations/gitlab/__init__.py)
- [integrations/gitlab/client.py](integrations/gitlab/client.py)
- [integrations/gitlab/setup.py](integrations/gitlab/setup.py)
- [integrations/gitlab/verifier.py](integrations/gitlab/verifier.py)
- [integrations/supabase/verifier.py](integrations/supabase/verifier.py)
- [integrations/verification/__init__.py](integrations/verification/__init__.py)
- [surfaces/cli/commands/gateway.py](surfaces/cli/commands/gateway.py)
- [surfaces/cli/wizard/integration_validators/mcp_validators.py](surfaces/cli/wizard/integration_validators/mcp_validators.py)
- [surfaces/cli/wizard/integration_validators/shared.py](surfaces/cli/wizard/integration_validators/shared.py)
- [tests/README.md](tests/README.md)
- [tests/cli/test_gateway_command.py](tests/cli/test_gateway_command.py)
- [tests/core/agent/orchestration/cross_surface_parity_harness.py](tests/core/agent/orchestration/cross_surface_parity_harness.py)
- [tests/core/agent/orchestration/test_conversation_window.py](tests/core/agent/orchestration/test_conversation_window.py)
- [tests/core/agent/orchestration/test_cross_surface_components.py](tests/core/agent/orchestration/test_cross_surface_components.py)
- [tests/core/agent/test_turn_snapshot_runtime_request.py](tests/core/agent/test_turn_snapshot_runtime_request.py)
- [tests/core/agent_harness/turns/test_transcript_compaction.py](tests/core/agent_harness/turns/test_transcript_compaction.py)
- [tests/core/state/test_agent_state.py](tests/core/state/test_agent_state.py)
- [tests/integrations/test_gitlab.py](tests/integrations/test_gitlab.py)
- [tests/integrations/test_verification_registry.py](tests/integrations/test_verification_registry.py)
- [tests/shared/integrations_api.py](tests/shared/integrations_api.py)
- [tests/shared/test_integrations_api_border.py](tests/shared/test_integrations_api_border.py)

</details>



This page details the organizational layout, coding standards, architectural conventions, and CI-enforced boundaries of the OpenSRE codebase. OpenSRE is structured as a modular framework for AI SRE agents, supporting local CLI usage, remote agentic messaging services, and automated CI repair pipelines.

---

## Package Tier Architecture & Import Boundaries

OpenSRE follows a strict layered architecture to prevent circular dependencies and maintain a clean separation of concerns. This hierarchy is codified in `docs/ARCHITECTURE.md` and enforced in CI via `import-linter` using the `.importlinter.strict` configuration file `[.importlinter.strict:6-27]().`

The architecture is organized into five dependency tiers where higher tiers may import lower tiers, but lower tiers must never import higher tiers `[docs/ARCHITECTURE.md:10-12]()`:

| Tier | Packages | May Import | Peer Rule / Restrictions |
| :--- | :--- | :--- | :--- |
| **Tier 1 (Top)** | `surfaces`, `gateway` | `bootstrap`, `tools`, `integrations`, `core`, `infrastructure`, `config` | Independent peers; must not import each other except tracked CLI/REPL gateway command edges `[docs/ARCHITECTURE.md:16-16]().` |
| **Tier 2** | `bootstrap` | `tools`, `integrations`, `core`, `infrastructure`, `config` | Composition root. The only package permitted to import `tools` and `integrations` simultaneously `[docs/ARCHITECTURE.md:17-17]().` |
| **Tier 3** | `tools`, `integrations` | `core`, `infrastructure`, `config` | Peers; must not import each other. Vendor-specific tools live under `integrations/<vendor>/tools/`, while neutral or cross-vendor tools live under `tools/` `[docs/ARCHITECTURE.md:18-19]().` |
| **Tier 4** | `core`, `infrastructure` | `config` | Siblings: mutually dependent and permitted to cross-import `[docs/ARCHITECTURE.md:20-20]().` |
| **Tier 5 (Bottom)** | `config` | — (none) | Independent configuration constants and settings; imports nothing first-party `[docs/ARCHITECTURE.md:21-21]().` |

### Import Boundary Enforcement

CI executes strict static import checks against `.importlinter.strict` `[.importlinter.strict:1-27]()`. Any unapproved direct import crossing these boundaries fails the test suite. Legacy import exceptions are tracked explicitly under `ignore_imports` within `.importlinter.strict` `[.importlinter.strict:28-55]()` to prevent new debt while refactoring proceeds.

```mermaid
flowchart TD
    subgraph T1["Tier 1 — Hosts"]
        SURFACES["surfaces"]
        GATEWAY["gateway"]
    end
    subgraph T2["Tier 2 — Composition Root"]
        BOOT["bootstrap"]
    end
    subgraph T3["Tier 3 — Capabilities"]
        TOOLS["tools"]
        INTEG["integrations"]
    end
    subgraph T4["Tier 4 — Runtime & Infrastructure"]
        CORE["core"]
        INFRA["infrastructure"]
    end
    subgraph T5["Tier 5 — Configuration"]
        CFG["config"]
    end

    SURFACES --> BOOT
    GATEWAY --> BOOT
    SURFACES --> TOOLS
    SURFACES --> INTEG
    GATEWAY --> TOOLS
    GATEWAY --> INTEG
    BOOT --> TOOLS
    BOOT --> INTEG

    TOOLS --> CORE
    TOOLS --> INFRA
    INTEG --> CORE
    INTEG --> INFRA

    CORE <--> INFRA

    CORE --> CFG
    INFRA --> CFG
```
**Sources:** `[.importlinter.strict:6-27]()`, `[docs/ARCHITECTURE.md:8-66]()`

---

## Surface & Border Tests

To preserve architectural invariants, the test suite includes specialized border tests under `tests/github_ci/` and package-level `tests/` directories. 

- **Integration API Borders**: `tests/shared/test_integrations_api_border.py` verifies that consumers import third-party vendors exclusively through their main public modules (`integrations.<vendor>`) rather than reaching into internal files `[tests/shared/test_integrations_api_border.py:1-13]()`.
- **Package Borders**: Tests such as `gateway/tests/test_package_borders.py` ensure that package DAG boundaries (e.g., ensuring scheduler components do not import gateway turn runners) remain intact `[gateway/AGENTS.md:126-129]()`.

**Sources:** `[tests/shared/test_integrations_api_border.py:1-13](), [gateway/AGENTS.md:126-129]()`

---

## Code Style & Static Analysis

OpenSRE enforces strict automated quality gates that mirror CI checks. Developers must run these gates locally before submitting contributions `[docs/DEVELOPMENT.md:20-34]()`:

- **Linting & Formatting**: `ruff` is used for code linting (`make lint`) and format checking (`make format-check`) `[docs/DEVELOPMENT.md:25-26]()`.
- **Type Checking**: `mypy` is run across core packages (`config`, `core`, `gateway`, `integrations`, `infrastructure`, `surfaces`, `tools`) via `make typecheck` `[docs/DEVELOPMENT.md:27]()`. All new code must be fully type-hinted.
- **Dependency Management**: `uv` is the mandatory package manager. Use `uv sync` to install dependencies and `uv run opensre` to execute commands within the local `.venv` checkout `[docs/DEVELOPMENT.md:10-18]()`.

**Sources:** `[docs/DEVELOPMENT.md:1-34]()`

---

## AGENTS.md Conventions & CONTRIBUTING

OpenSRE maintains local guidance files (`AGENTS.md`) at the repository root and within specific packages (e.g., `core/agent_harness/AGENTS.md`, `gateway/AGENTS.md`) to instruct AI agents and human contributors on strict structural rules:

1. **Skill Authoring Limits**: Files under `prompts/skills/**/SKILL.md` are strictly off-limits to automated edits by agents; agents may only propose prose changes for human review `[core/agent_harness/AGENTS.md:3-10]()`.
2. **Process Boot Separation**: Process bootstrap (`configure_process`) and agent construction (`DefaultHeadlessBuild`) are cleanly separated layers. Core packages must never import bootstrap modules `[core/agent_harness/AGENTS.md:32-39]()`.
3. **Gateway Isolation**: Gateway core packages must not import transports or web app handlers directly; composition is handled strictly in `controller.py` and `startup.py` `[gateway/AGENTS.md:58-61]()`.

**Sources:** `[core/agent_harness/AGENTS.md:1-39](), [gateway/AGENTS.md:58-61]()`

---

## Documentation Layout (`docs/`)

The `docs/` directory contains documentation for contributors, operators, and users, organized as follows:
- **`docs/ARCHITECTURE.md`**: Deep dive into package layers, module responsibilities, and import rules.
- **`docs/DEVELOPMENT.md`**: Contributor workflows, local setup, quality gates, and deployment guides `[docs/DEVELOPMENT.md:1-64]()`.
- **`docs/daily-updates/`**: Automatically generated engineering changelogs and PR scanning archives.

**Sources:** `[docs/DEVELOPMENT.md:1-64]()`, `[docs/ARCHITECTURE.md:1-142]()`

---

## Natural Language to Code Entity Mapping

### Investigation Pipeline Mapping
This diagram bridges user queries and alerts to concrete execution and tool invocation components in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery[""Why is the API slow?""]
        Alert[""Datadog Alert JSON""]
    end

    subgraph "Code Entity Space"
        Entry[""surfaces.entrypoint:main""]
        Session[""core.agent_harness.session:AgentSession""]
        Loop[""core.agent_harness.turns.orchestrator:run_turn""]
        LLM[""core.llm:AgentLLMClient""]
        ToolRegistry[""tools.registry_discovery:discover_tools""]
        Sandbox[""infrastructure.safety.sandbox:PythonSandbox""]
    end

    UserQuery -->|"CLI Command"| Entry
    Alert -->|"investigate -i"| Entry
    Entry -->|"Initializes"| Session
    Session -->|"Drives"| Loop
    Loop -->|"Requests Action"| LLM
    LLM -->|"Selects Tool"| ToolRegistry
    ToolRegistry -->|"Executes Code"| Sandbox
    Sandbox -->|"Returns Evidence"| Loop
```
**Sources:** `[.github/workflows/ci.yml:20-20]()`, `[docs/DEVELOPMENT.md:25-30]()`

### Project Hierarchy Mapping
This diagram links physical directory paths to their corresponding runtime roles across the OpenSRE architecture.

```mermaid
graph LR
    subgraph "Filesystem"
        DIR_CONFIG[""config/""]
        DIR_CORE[""core/""]
        DIR_TOOLS[""tools/""]
        DIR_INFRA[""infrastructure/""]
        DIR_SURF[""surfaces/""]
    end

    subgraph "Runtime Role"
        ROLE_VAL[""Environment & Constants""]
        ROLE_BRAIN[""Agent Reasoning & Memory""]
        ROLE_ACT[""Capability Implementation""]
        ROLE_SAFE[""Safety & Telemetry""]
        ROLE_UX[""Human-Agent Interface""]
    end

    DIR_CONFIG -.-> ROLE_VAL
    DIR_CORE -.-> ROLE_BRAIN
    DIR_TOOLS -.-> ROLE_ACT
    DIR_INFRA -.-> ROLE_SAFE
    DIR_SURF -.-> ROLE_UX

    ROLE_UX --> ROLE_BRAIN
    ROLE_BRAIN --> ROLE_ACT
    ROLE_ACT --> ROLE_SAFE
    ROLE_BRAIN --> ROLE_VAL
```
**Sources:** `[.importlinter.strict:6-27](), [docs/ARCHITECTURE.md:1-66]()`

---

# Page: Bootstrap, Entrypoints & Process Profiles

# Bootstrap, Entrypoints & Process Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bootstrap/adapters.py](bootstrap/adapters.py)
- [bootstrap/frozen_ca_bundle.py](bootstrap/frozen_ca_bundle.py)
- [bootstrap/process.py](bootstrap/process.py)
- [config/constants/tls.py](config/constants/tls.py)
- [gateway/tests/runtime/test_scheduler_runners.py](gateway/tests/runtime/test_scheduler_runners.py)
- [infrastructure/deployment/packaging/release_manifest.py](infrastructure/deployment/packaging/release_manifest.py)
- [infrastructure/process/__init__.py](infrastructure/process/__init__.py)
- [infrastructure/process/runtime_flags.py](infrastructure/process/runtime_flags.py)
- [infrastructure/scheduling/scheduler/runners.py](infrastructure/scheduling/scheduler/runners.py)
- [infrastructure/scheduling/scheduler/sources.py](infrastructure/scheduling/scheduler/sources.py)
- [infrastructure/scheduling/scheduler/tasks.py](infrastructure/scheduling/scheduler/tasks.py)
- [integrations/scheduled_agent_bootstrap.py](integrations/scheduled_agent_bootstrap.py)
- [opensre.spec](opensre.spec)
- [surfaces/cli/commands/package_smoke.py](surfaces/cli/commands/package_smoke.py)
- [surfaces/cli/commands/posthog_report.py](surfaces/cli/commands/posthog_report.py)
- [surfaces/cli/commands/sentry_digest.py](surfaces/cli/commands/sentry_digest.py)
- [surfaces/cli/runtime_flags.py](surfaces/cli/runtime_flags.py)
- [tests/bootstrap/test_adapters.py](tests/bootstrap/test_adapters.py)
- [tests/bootstrap/test_frozen_ca_bundle.py](tests/bootstrap/test_frozen_ca_bundle.py)
- [tests/bootstrap/test_process.py](tests/bootstrap/test_process.py)
- [tests/cli/test_context.py](tests/cli/test_context.py)
- [tests/cli/test_package_smoke.py](tests/cli/test_package_smoke.py)
- [tests/cli/test_smoke.py](tests/cli/test_smoke.py)
- [tests/packaging/test_frozen_entrypoint.py](tests/packaging/test_frozen_entrypoint.py)
- [tests/packaging/test_release_manifest.py](tests/packaging/test_release_manifest.py)
- [tests/scheduler/test_github_pr_sweep.py](tests/scheduler/test_github_pr_sweep.py)
- [tests/scheduler/test_tasks.py](tests/scheduler/test_tasks.py)

</details>



### Purpose and Scope
This page details how OpenSRE processes initialize across different deployment surfaces (CLI, interactive shell, gateway, web, and background workers). It covers the unified entrypoint configuration, the centralized `BootStep` table in `bootstrap/process.py`, decoupling adapter wiring in `bootstrap/adapters.py`, in-process embedded usage, and the PyInstaller packaging pipeline including frozen CA bundle handling and descriptor baking.

---

## 1. Unified Entrypoint & Process Bootstrapping

OpenSRE consolidates process startup around a shared configuration engine. Whether invoked via the Click CLI, the background gateway daemon, cron workers, or embedded in-process APIs, every process initializes through a defined `ProcessProfile` mapped to an ordered sequence of `BootStep` tasks [bootstrap/process.py:38-140]().

The centralized boot engine prevents surfaces from inventing divergent initialization sequences or introducing cyclic package dependencies.

### Diagram: Process Initialization Architecture
```mermaid
graph TD
    subgraph "Entrypoints"
        E1["surfaces/entrypoint.py"] --> P1["CLI_PROFILE"]
        E1 --> P2["GATEWAY_PROFILE"]
        E1 --> P3["SCHEDULER_WORKER_PROFILE"]
    end

    subgraph "Bootstrap Engine [bootstrap/process.py]"
        P1 --> CP["configure_process()"]
        P2 --> CP
        P3 --> CP
        CP --> BS["BootStep Table"]
    end

    subgraph "Execution Steps [bootstrap/adapters.py]"
        BS --> S1["_run_env()"]
        BS --> S2["_run_sentry()"]
        BS --> S3["_run_harness_adapters()"]
        BS --> S4["_run_scheduler_runners()"]
        BS --> S5["_run_skills_pull()"]
    end

    Sources: "Sources: bootstrap/process.py, bootstrap/adapters.py, surfaces/entrypoint.py"
```

---

## 2. Process Profiles and the `BootStep` Table

In `bootstrap/process.py`, process profiles define which initialization steps are executed [bootstrap/process.py:74-140](). The available `BootStep` enumeration controls the sequence:

```
ENV → SENTRY → HARNESS_ADAPTERS → SCHEDULER_RUNNERS → CAPABILITY_WARNINGS → PRELOAD_LLM → SKILLS_PULL
```

### Profile Definitions Table

| Profile Name (`ProcessName`) | Associated Steps (`BootStep`) | Sentry Entrypoint | Target Host Role |
| :--- | :--- | :--- | :--- |
| `CLI` | `ENV`, `SKILLS_PULL` | `CLI` | Standard command-line invocation (`opensre ask`, etc.) [bootstrap/process.py:84-88]() |
| `GATEWAY` | `ENV`, `SENTRY`, `HARNESS_ADAPTERS`, `CAPABILITY_WARNINGS`, `PRELOAD_LLM`, `SKILLS_PULL` | `GATEWAY` | Hosted multi-transport service container [bootstrap/process.py:89-102]() |
| `WEB` | `ENV`, `SENTRY`, `HARNESS_ADAPTERS` | `WEBAPP` | Web application dashboard backend [bootstrap/process.py:103-107]() |
| `SCHEDULER_WORKER` | `ENV`, `SENTRY`, `HARNESS_ADAPTERS`, `SCHEDULER_RUNNERS`, `SKILLS_PULL` | `SCHEDULER` | Dedicated daemon running `opensre cron start` [bootstrap/process.py:108-124]() |
| `SCHEDULED_COMMAND` | `ENV`, `HARNESS_ADAPTERS`, `SCHEDULER_RUNNERS` | `CLI` | Command-line dispatching scheduled work items [bootstrap/process.py:125-132]() |
| `EMBEDDED` | `ENV`, `HARNESS_ADAPTERS` | `CLI` | In-process API embedding inside third-party code [bootstrap/process.py:133-139]() |

Sources: `bootstrap/process.py`

---

## 3. Adapter Wiring (`bootstrap/adapters.py`)

Because strict import boundaries prohibit `surfaces` and `gateway` from importing each other directly, `bootstrap/adapters.py` acts as the composition bridge [bootstrap/adapters.py:1-10](). It provides deferred registration functions to link core tool registries, vendor integrations, and execution runtimes without creating circular module dependencies.

### Key Adapter Functions
* `install_harness_adapters()`: Registers integration and tool adapters through which the agent harness resolves capabilities, alongside headless subprocess presenters and setup commands [bootstrap/adapters.py:21-43]().
* `scheduler_runners()`: Assembles the `SchedulerRunners` bundle containing `run_scheduled_agent_digest` and `runs_model_turn` for scheduled background tasks [bootstrap/adapters.py:45-57]().
* `scheduled_delivery_adapters()`: Maps messaging providers (`TELEGRAM`, `SLACK`, `DISCORD`, `ROCKETCHAT`, `INTERACTIVE_SHELL`) to their respective delivery mechanisms [bootstrap/adapters.py:60-85]().
* `install_cli_auth_checker()`: Binds the CLI authentication validation logic to integration checks, deferring heavy imports until auth status is requested [bootstrap/adapters.py:92-106]().

Sources: `bootstrap/adapters.py`

---

## 4. Embedded In-Process API (`embedded.py`)

When OpenSRE is embedded as an SDK inside external Python applications rather than run as a standalone CLI or daemon, it opts into the `EMBEDDED` process profile (`EMBEDDED_PROFILE`) [bootstrap/process.py:133-139](). 

This profile bypasses CLI-specific rendering and daemon workers, executing only:
1. `BootStep.ENV`: Initializes environment variables and `.env` files [bootstrap/process.py:142-145]().
2. `BootStep.HARNESS_ADAPTERS`: Installs tool and integration registries so the core agent harness can resolve actions programmatically [bootstrap/process.py:154-157]().

Sources: `bootstrap/process.py`, `bootstrap/adapters.py`

---

## 5. PyInstaller, Frozen Entrypoints & CA Bundles

When distributed as a self-contained binary via PyInstaller (`opensre.spec`), OpenSRE packages bytecode, assets, and dependencies into a single executable bundle [opensre.spec:1-123]().

### Diagram: PyInstaller Packaging & Release Workflow
```mermaid
graph TD
    subgraph "Build Artifacts"
        SP["opensre.spec"] --> RM["release_manifest.py"]
        RM --> HI["runtime_hidden_imports()"]
        RM --> SK["skill_data_entries()"]
        RM --> DI["dump_descriptor_index()"]
    end

    subgraph "PyInstaller Analysis"
        HI --> AI["Analysis(surfaces/entrypoint.py)"]
        SK --> AI
        DI --> AI
        AI --> EX["EXE / COLLECT Bundles"]
    end

    subgraph "Runtime Verification"
        EX --> SM["opensre _package-smoke"]
        SM --> CA["use_bundled_ca_certificates()"]
    end

    Sources: "Sources: opensre.spec, infrastructure/deployment/packaging/release_manifest.py, surfaces/cli/commands/package_smoke.py"
```

### Frozen CA Bundle Management
Self-contained PyInstaller binaries bundle a `libcrypto` library compiled against reference paths that do not exist on user machines (e.g., Homebrew build paths on macOS). As a result, standard HTTPS calls via `urllib` fail with `CERTIFICATE_VERIFY_FAILED`.

To resolve this without overriding user-configured custom corporate CAs or environment variables, `bootstrap/frozen_ca_bundle.py` inspects the default verification paths upon boot [bootstrap/frozen_ca_bundle.py:20-45]():
* If `SSL_CERT_FILE` or `SSL_CERT_DIR` are explicitly set by the user or an env file, they are preserved [bootstrap/frozen_ca_bundle.py:32-33]().
* If OpenSSL's compiled-in `cafile` does not exist locally, `use_bundled_ca_certificates()` automatically assigns `certifi`'s CA bundle to `SSL_CERT_FILE` [bootstrap/frozen_ca_bundle.py:37-44]().

### Release Smoke Testing (`_package-smoke`)
Hidden CLI command `_package-smoke` ensures that frozen distribution artifacts contain all necessary bundled code, action skills, tool descriptor indexes, and trusted CA certificates [surfaces/cli/commands/package_smoke.py:86-148](). It runs automatically during release validation pipelines to fail-closed on incomplete builds.

Sources: `bootstrap/frozen_ca_bundle.py`, `opensre.spec`, `surfaces/cli/commands/package_smoke.py`, `tests/packaging/test_release_manifest.py`

---

# Page: Agent Harness & Core Runtime

# Agent Harness & Core Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agent_harness/__init__.py](core/agent_harness/__init__.py)
- [core/agent_harness/harness.py](core/agent_harness/harness.py)
- [core/agent_harness/ports.py](core/agent_harness/ports.py)
- [core/agent_harness/tools/tool_provider.py](core/agent_harness/tools/tool_provider.py)
- [core/agent_harness/turns/headless_adapters.py](core/agent_harness/turns/headless_adapters.py)
- [core/agent_harness/turns/headless_build.py](core/agent_harness/turns/headless_build.py)
- [infrastructure/observability/trace/submitted_messages.py](infrastructure/observability/trace/submitted_messages.py)
- [infrastructure/scheduling/scheduler/executor.py](infrastructure/scheduling/scheduler/executor.py)
- [infrastructure/scheduling/scheduler/run_history.py](infrastructure/scheduling/scheduler/run_history.py)
- [infrastructure/scheduling/scheduler/storage/run_record_store.py](infrastructure/scheduling/scheduler/storage/run_record_store.py)
- [integrations/github/pr_sweep_runner.py](integrations/github/pr_sweep_runner.py)
- [integrations/posthog/report_runner.py](integrations/posthog/report_runner.py)
- [integrations/sentry/morning_digest_runner.py](integrations/sentry/morning_digest_runner.py)
- [main.py](main.py)
- [surfaces/cli/ask/file_input.py](surfaces/cli/ask/file_input.py)
- [surfaces/cli/ask/service.py](surfaces/cli/ask/service.py)
- [surfaces/cli/commands/ask.py](surfaces/cli/commands/ask.py)
- [surfaces/cli/startup.py](surfaces/cli/startup.py)
- [tests/cli/test_ask_command.py](tests/cli/test_ask_command.py)
- [tests/cli/test_ask_service.py](tests/cli/test_ask_service.py)
- [tests/cli/test_startup.py](tests/cli/test_startup.py)
- [tests/core/agent_harness/test_harness_start.py](tests/core/agent_harness/test_harness_start.py)
- [tests/core/agent_harness/test_headless_build.py](tests/core/agent_harness/test_headless_build.py)
- [tests/scheduler/test_run_history.py](tests/scheduler/test_run_history.py)

</details>



## Overview & Scope

The `core/` package and agent harness form the central orchestration engine of OpenSRE. It handles tool-calling turns, assembles prompts, persists chat and investigation sessions, and communicates with LLM providers across different runtime surfaces (CLI, interactive shell, gateway, and background workers). 

The architecture bridges "Natural Language Space" (user intents, questions, and natural language prompts) to "Code Entity Space" (sessions, state protocols, registered tools, and LLM transport clients) through structured abstraction boundaries defined in `core/agent_harness/` [core/agent_harness/harness.py:1-23]().

```mermaid
---
title: "Agent Harness Request Flow and Code Entity Mapping"
---
graph TD
    subgraph "Natural Language Space"
        NL_PROMPT["User Prompt / Chat Message"]
    end

    subgraph "Code Entity Space: Harness Entrypoints"
        SESSION["AgentSession (core/agent_harness/harness.py)"]
        CONFIG["SessionConfig (core/agent_harness/harness.py)"]
        BUILD["DefaultHeadlessBuild (core/agent_harness/turns/headless_build.py)"]
    end

    subgraph "Code Entity Space: Core Ports & Runtime"
        PORTS["OutputSink / SessionState (core/agent_harness/ports.py)"]
        AGENT["HeadlessAgent (core/agent_harness/turns/headless_agent.py)"]
        TOOLS["DefaultToolProvider (core/agent_harness/tools/tool_provider.py)"]
    end

    NL_PROMPT --> SESSION
    CONFIG --> SESSION
    SESSION --> BUILD
    BUILD --> AGENT
    AGENT --> PORTS
    AGENT --> TOOLS
```
Sources: [core/agent_harness/harness.py:74-160](), [core/agent_harness/turns/headless_build.py:95-186](), [core/agent_harness/ports.py:35-178]()

---

## Subsystems & Child Pages Overview

The core runtime is divided into five major subsystems, each detailed in its respective child page. 

```mermaid
---
title: "Core Runtime Subsystem Hierarchy and Child Page Mapping"
---
graph LR
    subgraph "Core Runtime (core/)"
        TO["Turn Orchestration (2.1)"]
        PA["Prompt Assembly (2.2)"]
        SG["Sessions & Goals (2.3)"]
        LLM["LLM Clients (2.4)"]
        ST["State & Messages (2.5)"]
    end

    TO --> TO_DETAIL["Turn Orchestration & ReAct Loop"]
    PA --> PA_DETAIL["Prompt Assembly & Runtime Facts & Skills System"]
    SG --> SG_DETAIL["Sessions, Goals & Task Plans"]
    LLM --> LLM_DETAIL["LLM Clients & Provider Abstraction"]
    ST --> ST_DETAIL["State, Messages & Token Accounting"]
```
Sources: [core/agent_harness/__init__.py:1-53](), [core/agent_harness/harness.py:1-23]()

---

### 2.1 Turn Orchestration & ReAct Loop

The turn orchestration layer manages the execution of individual conversation turns and ReAct (Reason + Act) iterations. It coordinates `run_turn`, `ActionTurnPlan`, orchestrator drivers, the core ReAct loop, headless adapters such as `DefaultHeadlessBuild`, tool execution contracts, duplicate-action guards, and the formatting of display text into a `TurnSnapshot` [core/agent_harness/harness.py:126-173]().

For detailed implementation details, see [2.1 Turn Orchestration & ReAct Loop](#).

Sources: [core/agent_harness/harness.py:126-173](), [core/agent_harness/turns/headless_build.py:56-186]()

---

### 2.2 Prompt Assembly & Runtime Facts

The prompt infrastructure handles prompt construction through `PromptEnvelope`, prompt kernel tiers, action prompt assembly, and the insertion of runtime facts blocks. It incorporates persona specifications from `opensre_system_prompt.md`, loop templates, goal contracts, and the skill authoring and discovery subsystem [core/agent_harness/__init__.py:15-31]().

For detailed implementation details, see [2.2 Prompt Assembly & Runtime Facts](#).

Sources: [core/agent_harness/__init__.py:15-31]()

---

### 2.3 Sessions, Goals & Task Plans

Session management covers the full session lifecycle via `SessionManager` and `SessionCore`, backed by a JSONL persistence store equipped with file locking. It also manages runtime memory, pending choices and offers, multi-turn continuation via `SessionGoal` (`run_until`, `evaluate`, `judge`), and the task plan subsystem (`update_plan`, plan evidence, and plan hooks) [core/agent_harness/harness.py:32-47]().

For detailed implementation details, see [2.3 Sessions, Goals & Task Plans](#).

Sources: [core/agent_harness/harness.py:32-47]()

---

### 2.4 LLM Clients & Provider Abstraction

Communication with Large Language Models is abstracted through `core/llm/`, supporting both direct SDK transports and LiteLLM wrappers. The provider registry supports Anthropic, OpenAI, Azure, Bedrock, Vertex, Ollama, and OpenAI-compatible endpoints via `AgentLLMClient`, managing context budgets, retry logic, invoke error classification, and Anthropic cache markers [core/agent_harness/ports.py:20-33]().

For detailed implementation details, see [2.4 LLM Clients & Provider Abstraction](#).

Sources: [core/agent_harness/ports.py:20-33]()

---

### 2.5 State, Messages & Token Accounting

State management in `core/state/` maintains agent transcripts, window compaction, provider-specific message mapping adapters, token accounting, turn result structures, and final work outcome and goal reviews [core/agent_harness/ports.py:65-97]().

For detailed implementation details, see [2.5 State, Messages & Token Accounting](#).

Sources: [core/agent_harness/ports.py:65-97]()

---

# Page: Turn Orchestration & ReAct Loop

# Turn Orchestration & ReAct Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agent_harness/ports.py](core/agent_harness/ports.py)
- [core/agent_harness/prompts/action/text.py](core/agent_harness/prompts/action/text.py)
- [core/agent_harness/prompts/action/turn_interaction.py](core/agent_harness/prompts/action/turn_interaction.py)
- [core/agent_harness/prompts/opensre_system_prompt.md](core/agent_harness/prompts/opensre_system_prompt.md)
- [core/agent_harness/prompts/skills/onboarding-github-ci/test_onboarding_workflow.py](core/agent_harness/prompts/skills/onboarding-github-ci/test_onboarding_workflow.py)
- [core/agent_harness/session/integration_resolution.py](core/agent_harness/session/integration_resolution.py)
- [core/agent_harness/session/lifecycle.py](core/agent_harness/session/lifecycle.py)
- [core/agent_harness/session/session_core.py](core/agent_harness/session/session_core.py)
- [core/agent_harness/spi/prompt_chrome.py](core/agent_harness/spi/prompt_chrome.py)
- [core/agent_harness/tools/tool_provider.py](core/agent_harness/tools/tool_provider.py)
- [core/agent_harness/turns/action_dedup.py](core/agent_harness/turns/action_dedup.py)
- [core/agent_harness/turns/action_driver.py](core/agent_harness/turns/action_driver.py)
- [core/agent_harness/turns/conversation_recording.py](core/agent_harness/turns/conversation_recording.py)
- [core/agent_harness/turns/display_text.py](core/agent_harness/turns/display_text.py)
- [core/agent_harness/turns/headless_adapters.py](core/agent_harness/turns/headless_adapters.py)
- [core/agent_harness/turns/headless_build.py](core/agent_harness/turns/headless_build.py)
- [core/agent_harness/turns/orchestrator.py](core/agent_harness/turns/orchestrator.py)
- [core/agent_harness/turns/turn_snapshot.py](core/agent_harness/turns/turn_snapshot.py)
- [core/domain/types/tools.py](core/domain/types/tools.py)
- [core/llm/transports/litellm/clients.py](core/llm/transports/litellm/clients.py)
- [core/tool/execution.py](core/tool/execution.py)
- [gateway/tests/test_harness_behaviour_border.py](gateway/tests/test_harness_behaviour_border.py)
- [surfaces/cli/ask/file_input.py](surfaces/cli/ask/file_input.py)
- [surfaces/cli/ask/service.py](surfaces/cli/ask/service.py)
- [surfaces/cli/commands/ask.py](surfaces/cli/commands/ask.py)
- [surfaces/cli/startup.py](surfaces/cli/startup.py)
- [surfaces/interactive_shell/ui/action_rendering.py](surfaces/interactive_shell/ui/action_rendering.py)
- [tests/cli/test_ask_command.py](tests/cli/test_ask_command.py)
- [tests/cli/test_ask_service.py](tests/cli/test_ask_service.py)
- [tests/cli/test_startup.py](tests/cli/test_startup.py)
- [tests/core/agent/orchestration/test_action_prompt.py](tests/core/agent/orchestration/test_action_prompt.py)
- [tests/core/agent/orchestration/test_duplicate_action_guard.py](tests/core/agent/orchestration/test_duplicate_action_guard.py)
- [tests/core/agent/orchestration/test_quiet_shell_display.py](tests/core/agent/orchestration/test_quiet_shell_display.py)
- [tests/core/agent/prompts/test_goal_contract.py](tests/core/agent/prompts/test_goal_contract.py)
- [tests/core/agent/prompts/test_system_prompt_markdown.py](tests/core/agent/prompts/test_system_prompt_markdown.py)
- [tests/core/agent/prompts/test_turn_interaction.py](tests/core/agent/prompts/test_turn_interaction.py)
- [tests/core/agent_harness/session/test_session_characterization.py](tests/core/agent_harness/session/test_session_characterization.py)
- [tests/core/agent_harness/test_action_turn_outcome.py](tests/core/agent_harness/test_action_turn_outcome.py)
- [tests/core/agent_harness/test_headless_build.py](tests/core/agent_harness/test_headless_build.py)
- [tests/core/agent_harness/test_integration_cache_stamp.py](tests/core/agent_harness/test_integration_cache_stamp.py)
- [tests/core/agent_harness/turns/test_generic_tool_payload.py](tests/core/agent_harness/turns/test_generic_tool_payload.py)
- [tests/core/agent_harness/turns/test_update_plan_display.py](tests/core/agent_harness/turns/test_update_plan_display.py)
- [tests/core/runtime/llm/test_litellm_compat.py](tests/core/runtime/llm/test_litellm_compat.py)
- [tests/core/tool/test_execution.py](tests/core/tool/test_execution.py)
- [tests/interactive_shell/session/test_session_facets.py](tests/interactive_shell/session/test_session_facets.py)
- [tests/interactive_shell/test_harness_api_border.py](tests/interactive_shell/test_harness_api_border.py)
- [tests/interactive_shell/ui/test_action_rendering.py](tests/interactive_shell/ui/test_action_rendering.py)

</details>



This page details the core agent harness execution engine, covering `run_turn`, `ActionTurnPlan`, action drivers, orchestrators, the ReAct loop, headless execution adapters (`DefaultHeadlessBuild`), tool execution contracts, duplicate-action guards, display text formatting, and `TurnSnapshot`.

---

## 1. Overview & Architecture

OpenSRE utilizes a decoupled **ReAct (Reason + Act)** architecture to drive incident investigations, CI repairs, and interactive chat. The system separates reasoning loop logic from execution surfaces (such as the interactive terminal shell or headless API/tests) via structural ports (`core/agent_harness/ports.py`) [core/agent_harness/ports.py:1-9]().

### Natural Language Space to Code Entity Space

```mermaid
graph TD
  subgraph "Natural Language Space"
    NLTurn["Chat Turn / User Request"]
    NLPlan["Multi-step Turn Plan"]
    NLReason["Reason & Act Loop"]
    NLHeadless["Headless Execution / Smokes"]
  end

  subgraph "Code Entity Space"
    RunTurn["core.agent_harness.turns.orchestrator.run_turn"]
    ActionTurnPlan["core.agent_harness.turns.action_driver.ActionTurnPlan"]
    ReactLoop["core.agent.react_loop.ReactLoop"]
    DefaultHeadlessBuild["core.agent_harness.turns.headless_build.DefaultHeadlessBuild"]
  end

  NLTurn --> RunTurn
  NLPlan --> ActionTurnPlan
  NLReason --> ReactLoop
  NLHeadless --> DefaultHeadlessBuild
```
**Sources:** [core/agent_harness/turns/orchestrator.py:111-130](), [core/agent_harness/turns/action_driver.py:143-164]()

---

## 2. Turn Orchestration (`run_turn`)

Every interaction — whether an interactive REPL turn or a scheduled background check — flows through `core/agent_harness/turns/orchestrator.py` via `run_turn` [core/agent_harness/turns/orchestrator.py:1-4]().

### Execution Pipeline

1. **Active Skill Catalog Binding**: Binds a per-turn skill catalog so that any skill released or pulled mid-turn applies immediately [core/agent_harness/turns/orchestrator.py:131-134]().
2. **Prompt Turn Recording**: Instantiates `record_prompt_turn` for prompt logging and telemetry [core/agent_harness/turns/orchestrator.py:134]().
3. **Trace & Observation Span**: Inherits the active trace session (`inherit_trace_session`) and opens an observation span named `handle-turn` [core/agent_harness/turns/orchestrator.py:135-141]().
4. **Action Driving & Result Finalization**: Delegates to internal orchestrator helpers to invoke `execute_actions` and finalize turn accounting [core/agent_harness/turns/orchestrator.py:142-151]().

```mermaid
graph TD
  subgraph "Code Entity Space"
    RunTurn["core.agent_harness.turns.orchestrator.run_turn"]
    SkillCatalog["core.agent_harness.prompts.skills.active_skill_catalog"]
    PromptRecorder["infrastructure.analytics.prompt_log.lifecycle.record_prompt_turn"]
    ObserveSpan["infrastructure.observability.trace.observations.observe_span"]
    ExecuteActions["core.agent_harness.turns.action_driver.execute_actions"]
  end

  RunTurn --> SkillCatalog
  RunTurn --> PromptRecorder
  RunTurn --> ObserveSpan
  ObserveSpan --> ExecuteActions
```
**Sources:** [core/agent_harness/turns/orchestrator.py:111-151]()

---

## 3. Action Driving & `ActionTurnPlan`

The action tool-calling turn driver resides in `core/agent_harness/turns/action_driver.py` [core/agent_harness/turns/action_driver.py:1-11](). It is decoupled from terminal surfaces and coordinates tool execution through `ToolProvider` ports.

### `ActionTurnPlan` Data Structure

`ActionTurnPlan` encapsulates the runtime configuration for a single action turn:

```python
@dataclass(frozen=True)
class ActionTurnPlan:
    agent: Agent[Any]
    user_message: str
    llm: Any
    max_iterations: int
    deferred_replies: list[str] = field(default_factory=list)
    prompt_skill: str = ""
    prompt_context: str = ""
    history: tuple[Any, ...] = ()
    prompt_size: PromptSize | None = None
    value_insights: set[str] = field(default_factory=set)
    goal: Goal | None = None
```
*(Source: `core/agent_harness/turns/action_driver.py:142-163`)*

`ActionTurnPlan` handles deferred replies, active skill bodies, replayed message history, prompt size measurements, and goal validation.

**Sources:** [core/agent_harness/turns/action_driver.py:1-163]()

---

## 4. ReAct Loop & Safeguards

The core iterative reasoning and tool execution cycle is managed by `ReactLoop` (`core/agent/react_loop.py`).

### Loop Lifecycle & Safeguards
* **Budget Enforcement**: Context and token budgets are evaluated prior to LLM invocation [core/agent/react_loop.py:161-163]().
* **Iteration Caps**: Enforces an absolute ceiling (`_MAX_TOOL_CALLING_ITERATIONS = 64`) to prevent infinite recursion or runaways [core/agent_harness/turns/action_driver.py:126]().
* **Stagnation Guards**: Limits stagnant tool iterations (`_MAX_STAGNANT_TOOL_ITERATIONS = 3`) where identical tool calls produce duplicate results [core/agent_harness/turns/action_driver.py:127]().
* **Duplicate-Action Guards**: Mitigates prompt loops by fingerprinting tool arguments and short-circuiting duplicate calls via `core/agent_harness/turns/action_dedup.py` [core/agent_harness/turns/action_dedup.py:1-63]().

**Sources:** [core/agent/react_loop.py:1-200](), [core/agent_harness/turns/action_driver.py:123-127](), [core/agent_harness/turns/action_dedup.py:1-63]()

---

## 5. Headless Adapters & `DefaultHeadlessBuild`

To support headless runs, API workers, and automated test environments without requiring terminal I/O, OpenSRE provides minimal in-memory adapters.

### Key Headless Classes (`core/agent_harness/turns/headless_adapters.py`)
* `InMemorySessionState`: List-backed implementation of `SessionState` for headless runs [core/agent_harness/turns/headless_adapters.py:27-28]().
* `BufferOutputSink`: Captures all output lines and streamed chunks into memory buffers for assertion [core/agent_harness/turns/headless_adapters.py:70-75]().
* `NullToolProvider`: Supplies an empty action tool set and no-op observers [core/agent_harness/turns/headless_adapters.py:118-119]().
* `NoopTurnAccounting`: Bypasses telemetry and metrics recording during smoke tests [core/agent_harness/turns/headless_adapters.py:152-153]().

`DefaultHeadlessBuild` wires these adapters together for programmatic agent execution.

**Sources:** [core/agent_harness/turns/headless_adapters.py:1-166]()

---

## 6. Tool Execution Contracts, Display Formatting & `TurnSnapshot`

### Tool Execution Contracts
Tools executed during a turn adhere to contracts defined in `core/tool/execution.py` [core/tool/execution.py:1-1](). They manage side-effect levels (`SideEffectLevel`), hooks (`ToolExecutionHooks`), input sanitization (`public_tool_input`), and failure summarization (`summarize_tool_failures`) [core/agent_harness/turns/action_driver.py:104-109]().

### Display Text Formatting
The module `core/agent_harness/turns/display_text.py` handles formatting of tool outputs, capping payload sizes for display, identifying outcome reports, stripping plan snapshots from raw logs, and rendering preferred response text [core/agent_harness/turns/action_driver.py:66-76]().

### `TurnSnapshot`
`TurnSnapshot` (`core/agent_harness/turns/turn_snapshot.py`) provides an immutable, point-in-time snapshot of session state, conversation messages, configured integrations, reasoning effort choices, and active VCS repository scopes used during prompt assembly [tests/core/agent/orchestration/test_action_prompt.py:51-60]().

**Sources:** [core/agent_harness/turns/action_driver.py:66-110](), [core/agent_harness/turns/turn_snapshot.py:1-50](), [tests/core/agent/orchestration/test_action_prompt.py:51-60]()

---

# Page: Prompt Assembly & Runtime Facts

# Prompt Assembly & Runtime Facts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/release_paths.py](.github/ci/release_paths.py)
- [core/agent_harness/prompts/action/assemble.py](core/agent_harness/prompts/action/assemble.py)
- [core/agent_harness/prompts/action/text.py](core/agent_harness/prompts/action/text.py)
- [core/agent_harness/prompts/kernel/envelope.py](core/agent_harness/prompts/kernel/envelope.py)
- [core/agent_harness/prompts/kernel/surfaces.py](core/agent_harness/prompts/kernel/surfaces.py)
- [core/agent_harness/prompts/loop_templates/__init__.py](core/agent_harness/prompts/loop_templates/__init__.py)
- [core/agent_harness/prompts/loop_templates/catalog.py](core/agent_harness/prompts/loop_templates/catalog.py)
- [core/agent_harness/prompts/loop_templates/code-scanning.md](core/agent_harness/prompts/loop_templates/code-scanning.md)
- [core/agent_harness/prompts/loop_templates/main-ci.md](core/agent_harness/prompts/loop_templates/main-ci.md)
- [core/agent_harness/prompts/loop_templates/merge-conflicts.md](core/agent_harness/prompts/loop_templates/merge-conflicts.md)
- [core/agent_harness/prompts/loop_templates/pr-ci.md](core/agent_harness/prompts/loop_templates/pr-ci.md)
- [core/agent_harness/prompts/opensre_system_prompt.md](core/agent_harness/prompts/opensre_system_prompt.md)
- [core/agent_harness/prompts/runtime_facts/render.py](core/agent_harness/prompts/runtime_facts/render.py)
- [core/agent_harness/spi/prompt_chrome.py](core/agent_harness/spi/prompt_chrome.py)
- [core/agent_harness/turns/action_driver.py](core/agent_harness/turns/action_driver.py)
- [core/agent_harness/turns/display_text.py](core/agent_harness/turns/display_text.py)
- [core/agent_harness/turns/orchestrator.py](core/agent_harness/turns/orchestrator.py)
- [gateway/tests/test_harness_behaviour_border.py](gateway/tests/test_harness_behaviour_border.py)
- [surfaces/interactive_shell/ui/action_rendering.py](surfaces/interactive_shell/ui/action_rendering.py)
- [tests/core/agent/orchestration/test_action_prompt.py](tests/core/agent/orchestration/test_action_prompt.py)
- [tests/core/agent/orchestration/test_quiet_shell_display.py](tests/core/agent/orchestration/test_quiet_shell_display.py)
- [tests/core/agent/prompts/test_goal_contract.py](tests/core/agent/prompts/test_goal_contract.py)
- [tests/core/agent/prompts/test_system_prompt_markdown.py](tests/core/agent/prompts/test_system_prompt_markdown.py)
- [tests/core/agent/test_prompt_envelope.py](tests/core/agent/test_prompt_envelope.py)
- [tests/core/agent_harness/prompts/test_loop_templates.py](tests/core/agent_harness/prompts/test_loop_templates.py)
- [tests/core/agent_harness/prompts/test_runtime_facts_block.py](tests/core/agent_harness/prompts/test_runtime_facts_block.py)
- [tests/core/agent_harness/test_action_turn_outcome.py](tests/core/agent_harness/test_action_turn_outcome.py)
- [tests/core/agent_harness/turns/test_generic_tool_payload.py](tests/core/agent_harness/turns/test_generic_tool_payload.py)
- [tests/core/agent_harness/turns/test_update_plan_display.py](tests/core/agent_harness/turns/test_update_plan_display.py)
- [tests/github_ci/test_release_safety.py](tests/github_ci/test_release_safety.py)
- [tests/interactive_shell/test_harness_api_border.py](tests/interactive_shell/test_harness_api_border.py)
- [tests/interactive_shell/ui/test_action_rendering.py](tests/interactive_shell/ui/test_action_rendering.py)

</details>



This page covers the implementation of prompt assembly, structured prompt envelopes, runtime facts, the OpenSRE system persona, loop templates, and goal contracts in OpenSRE. The system uses a tiered block architecture to optimize LLM performance and cost via Anthropic-style prompt caching, while maintaining a structured ReAct loop for autonomous reliability engineering.

For details on authoring and publishing workflows, see [Skills System](#2.2.1).

---

## 1. PromptEnvelope & Prompt Kernel Tiers

OpenSRE assembles prompts using a structured block approach defined in `core/agent_harness/prompts/kernel/envelope.py`. Instead of static text strings, prompts are composed of `PromptBlock` entities managed by a `PromptEnvelope` container. This allows the system to differentiate between stable instructions and volatile session data to enable efficient prefix caching.

The `PromptTier` enum classifies blocks by their change frequency, separating cacheable prefix items from ephemeral turn data [core/agent_harness/prompts/kernel/envelope.py:58-74]():

| Tier | Description | Cacheability |
| :--- | :--- | :--- |
| `STABLE` | Core system instructions, persona, and skill indexes. | **Cached** |
| `CONTEXT` | Environment facts, connected integrations, and repo metadata. | **Cached** |
| `VOLATILE` | Long-term memory or session-specific rebuilds. | **Cached** |
| `EPHEMERAL` | Current turn conversation history and interaction facts. | **Not Cached** |

The `PromptEnvelope` partitions these blocks via `render_cached()` and `render_ephemeral()`, ensuring that per-turn user messages do not invalidate the cached prefix [core/agent_harness/prompts/kernel/envelope.py:113-209]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    PB[PromptBlock] --> PE[PromptEnvelope]
    PT[PromptTier] --> PE
    end

    subgraph "Provider Boundary"
    PE --> RC["render_cached() -> STABLE, CONTEXT, VOLATILE"]
    PE --> RE["render_ephemeral() -> EPHEMERAL"]
    end

    subgraph "Natural Language Space"
    RC --> P["Persona, Rules, Static Facts"]
    RE --> T["Recent Conversation, Turn Interaction"]
    end
```
Sources: [core/agent_harness/prompts/kernel/envelope.py:58-174]()

---

## 2. Action Prompt Assembly & Runtime Facts

The action prompt used by the shell agent is assembled in `core/agent_harness/prompts/action/assemble.py`. It constructs the system prompt envelope by combining base rules, vendor fragments, skills indexes, and host runtime metadata.

Runtime facts are captured via `config.runtime_metadata` and injected into the prompt via `_runtime_facts_blocks()` [core/agent_harness/prompts/action/assemble.py:49-71](). Static facts hold for the session duration and sit within the cached prefix, while live facts change per turn.

```mermaid
graph TD
    subgraph "Code Entity Space"
    AS[build_action_system_prompt_envelope] --> SB[Action System Base]
    AS --> GK[Action Goal Kernel]
    AS --> RF[Runtime Facts Block]
    AS --> SK[Skills Index]
    end

    subgraph "Natural Language Space"
    SB --> NP["opensre_system_prompt.md Persona"]
    GK --> GR["Goal Rules & Finish Line"]
    RF --> FR["Host OS, Uptime, Memory"]
    SK --> SI["Available Skill Catalog"]
    end
```
Sources: [core/agent_harness/prompts/action/assemble.py:73-169]()

---

## 3. OpenSRE Persona & System Prompt

The agent's operating persona is defined in `core/agent_harness/prompts/opensre_system_prompt.md`. It establishes the agent as a senior production engineer AI agent mapping intent to reliability engineering tools [core/agent_harness/prompts/opensre_system_prompt.md:1-10]().

Key behavioral directives include:
- **Autonomy and Persistence**: Persist until tasks are handled end-to-end. Do not stop at analysis; execute implementations, verifications, and report outcomes [core/agent_harness/prompts/opensre_system_prompt.md:31-35]().
- **Narrative Styling**: Highlight actions with **bold** verbs and results with **bold** figures for high scannability [core/agent_harness/prompts/opensre_system_prompt.md:38-54]().
- **AGENTS.md Compliance**: Respect directory-level instructions for coding style and project structure [core/agent_harness/prompts/opensre_system_prompt.md:18-30]().
- **Direct CLI Execution**: Execute explicit `opensre` commands directly via `cli_exec` without searching the repository first [core/agent_harness/prompts/opensre_system_prompt.md:29]().

Sources: [core/agent_harness/prompts/opensre_system_prompt.md:1-65]()

---

## 4. Loop Templates & Goal Contracts

OpenSRE incorporates reusable loop templates under `core/agent_harness/prompts/loop_templates/` (such as `pr-ci.md`, `main-ci.md`, and `code-scanning.md`) to guide automated pipelines and recurring operations. These templates pair with `SessionGoal` contracts (`run_until`, evaluate, judge, progress, and continuation) to govern multi-turn execution and ensure clear termination criteria.

Sources: [core/agent_harness/prompts/loop_templates/catalog.py:1-40](), [core/agent_harness/session_goal/goal.py:1-50]()

---

## 5. Skills System Overview

OpenSRE supports dynamic workflow execution via markdown skill definitions (`SKILL.md`). Skills provide specialized guidance, prerequisite gates, and success criteria that attach to action tools during runtime.

For details on SKILL.md authoring conventions, the directory layout, skill execution tools (`skill_view`, `skill_entry`), and the registry publish/pull pipeline, see [Skills System](#2.2.1).

Sources: [core/agent_harness/prompts/skills/__init__.py:1-30]()

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/skills-sync.yml](.github/workflows/skills-sync.yml)
- [config/constants/github.py](config/constants/github.py)
- [config/constants/skill_prerequisites.py](config/constants/skill_prerequisites.py)
- [config/constants/skill_success.py](config/constants/skill_success.py)
- [core/agent_harness/prompts/skills/AGENTS.md](core/agent_harness/prompts/skills/AGENTS.md)
- [core/agent_harness/prompts/skills/_template/SKILL_TEMPLATE.md](core/agent_harness/prompts/skills/_template/SKILL_TEMPLATE.md)
- [core/agent_harness/prompts/skills/analyzing-local-repositories/SKILL.md](core/agent_harness/prompts/skills/analyzing-local-repositories/SKILL.md)
- [core/agent_harness/prompts/skills/analyzing-local-repositories/test_local_repositories_workflow.py](core/agent_harness/prompts/skills/analyzing-local-repositories/test_local_repositories_workflow.py)
- [core/agent_harness/prompts/skills/content/body.py](core/agent_harness/prompts/skills/content/body.py)
- [core/agent_harness/prompts/skills/fixing-github-merge-conflicts/SKILL.md](core/agent_harness/prompts/skills/fixing-github-merge-conflicts/SKILL.md)
- [core/agent_harness/prompts/skills/fixing-github-merge-conflicts/test_merge_conflicts_workflow.py](core/agent_harness/prompts/skills/fixing-github-merge-conflicts/test_merge_conflicts_workflow.py)
- [core/agent_harness/prompts/skills/snapshot/release_store.py](core/agent_harness/prompts/skills/snapshot/release_store.py)
- [core/agent_harness/spi/skill_releases.py](core/agent_harness/spi/skill_releases.py)
- [core/agent_harness/turns/action_menu_end.py](core/agent_harness/turns/action_menu_end.py)
- [core/tool_framework/skill_guidance.py](core/tool_framework/skill_guidance.py)
- [infrastructure/skills_registry/publish.py](infrastructure/skills_registry/publish.py)
- [infrastructure/skills_registry/puller.py](infrastructure/skills_registry/puller.py)
- [infrastructure/skills_registry/telemetry.py](infrastructure/skills_registry/telemetry.py)
- [infrastructure/terminal/spinner_frames.py](infrastructure/terminal/spinner_frames.py)
- [integrations/account_integrations.py](integrations/account_integrations.py)
- [integrations/github/tools/ci_health_scan/tool.py](integrations/github/tools/ci_health_scan/tool.py)
- [integrations/slack/verifier.py](integrations/slack/verifier.py)
- [surfaces/cli/commands/skills.py](surfaces/cli/commands/skills.py)
- [tests/cli/test_ask_progress.py](tests/cli/test_ask_progress.py)
- [tests/core/agent/orchestration/test_menu_turn_end.py](tests/core/agent/orchestration/test_menu_turn_end.py)
- [tests/core/agent/orchestration/test_skill_view_tool.py](tests/core/agent/orchestration/test_skill_view_tool.py)
- [tests/core/agent/test_tool_registry.py](tests/core/agent/test_tool_registry.py)
- [tests/core/agent_harness/prompts/test_skill_prerequisites.py](tests/core/agent_harness/prompts/test_skill_prerequisites.py)
- [tests/core/agent_harness/prompts/test_skill_success_criteria.py](tests/core/agent_harness/prompts/test_skill_success_criteria.py)
- [tests/core/tool_framework/test_skill_guidance.py](tests/core/tool_framework/test_skill_guidance.py)
- [tests/infrastructure/skills_registry/test_publish.py](tests/infrastructure/skills_registry/test_publish.py)
- [tests/infrastructure/skills_registry/test_puller.py](tests/infrastructure/skills_registry/test_puller.py)
- [tests/infrastructure/terminal/test_spinner_frames.py](tests/infrastructure/terminal/test_spinner_frames.py)
- [tests/integrations/slack/test_verifier.py](tests/integrations/slack/test_verifier.py)
- [tests/integrations/test_account_integrations.py](tests/integrations/test_account_integrations.py)
- [tests/interactive_shell/command_registry/test_setup_resume.py](tests/interactive_shell/command_registry/test_setup_resume.py)
- [tests/tools/interactive_shell/test_skill_entry.py](tests/tools/interactive_shell/test_skill_entry.py)
- [tests/tools/test_github_ci_health_scan.py](tests/tools/test_github_ci_health_scan.py)
- [tests/tools/test_registry.py](tests/tools/test_registry.py)
- [tests/tools/test_registry_skill_guidance.py](tests/tools/test_registry_skill_guidance.py)
- [tools/interactive_shell/actions/skill_entry.py](tools/interactive_shell/actions/skill_entry.py)
- [tools/interactive_shell/actions/skill_prerequisite_gate.py](tools/interactive_shell/actions/skill_prerequisite_gate.py)
- [tools/interactive_shell/actions/skill_view.py](tools/interactive_shell/actions/skill_view.py)
- [tools/registry.py](tools/registry.py)
- [tools/registry_skill_guidance.py](tools/registry_skill_guidance.py)

</details>



## Purpose and Scope
The Skills System in OpenSRE bridges high-level, human-authored natural language workflows (`SKILL.md` files) with the runtime agent harness, tool registry, and interactive shell execution surfaces. Skills provide structured, multi-step operating instructions for agents handling complex operational tasks (such as CI repair, incident investigation, or repository analysis). This page details the SKILL.md authoring contract, directory layout, action tools (`skill_view` and `skill_entry`), runtime prerequisite gates, success criteria tracking, declarative tool guidance attachment, and the cryptographic registry publish/pull pipeline.

Sources: `core/agent_harness/prompts/skills/AGENTS.md:1-53`, `core/agent_harness/prompts/skills/_template/SKILL_TEMPLATE.md:1-74` [core/agent_harness/prompts/skills/AGENTS.md:1-53]()

---

## 1. Directory Layout & SKILL.md Authoring Conventions

OpenSRE enforces a strict separation between human-owned instruction prose and execution logic. Every `SKILL.md` file in the tree is strictly human-owned; agents are prohibited from creating, editing, renaming, or deleting them (`[core/agent_harness/prompts/skills/AGENTS.md:3-15]()`). 

### Catalog and Storage Structure
Skills reside in structured directories under the prompts and skills package. Runtime catalog discovery, schema validation, and names are managed in `catalog/`, while Markdown resolution, body/reference loading, and index rendering reside in `content/` (`[core/agent_harness/prompts/skills/AGENTS.md:46-52]()`). The active catalog snapshot (`SkillCatalogSnapshot`) is loaded once per operation from one of three prioritized sources (`[core/agent_harness/prompts/skills/AGENTS.md:58-68]()`):
1. `OPENSRE_SKILLS_DIR` (exclusive local directory override).
2. The newest verified local release stored under `~/.opensre/skills/` that declares a matching `SKILLS_API_VERSION` and verifies successfully.
3. The bundled static tree.

### Frontmatter Schema
Every skill card requires a YAML frontmatter block adhering to the schema defined in `catalog/schema.py` (`[core/agent_harness/prompts/skills/AGENTS.md:105-134]`, `[core/agent_harness/prompts/skills/_template/SKILL_TEMPLATE.md:1-22]()`).

| Field | Contract & Description |
| --- | --- |
| `name` | Required stable lowercase kebab-case identifier; unique across cards (`[core/agent_harness/prompts/skills/AGENTS.md:115]()`). |
| `description` | Required nonempty discovery text stating behavior and activation conditions (`[core/agent_harness/prompts/skills/AGENTS.md:116]()`). |
| `metadata` | Required block containing `owner`, `last_changed_by`, `last_changed_at`, `version`, `usecases`, and `requires` (`[core/agent_harness/prompts/skills/AGENTS.md:123-125]()`). |
| `getting_started`, `demo_order` | Optional pair for interactive UI demo menus: nonempty demo label and positive integer order (`[core/agent_harness/prompts/skills/AGENTS.md:118]()`). |
| `includes` | Optional local Markdown files appended as shared instructions (`[core/agent_harness/prompts/skills/AGENTS.md:119]()`). |
| `recurring` | Optional boolean (`false` default); enables the recurring-skill cron runner (`[core/agent_harness/prompts/skills/AGENTS.md:120]()`). |
| `script_tools` | Optional pointer to `references/script-tools.md` declaring stdlib-only helper scripts (`[core/agent_harness/prompts/skills/AGENTS.md:121]()`). |

Sources: `core/agent_harness/prompts/skills/AGENTS.md:1-134`, `core/agent_harness/prompts/skills/_template/SKILL_TEMPLATE.md:1-74` [core/agent_harness/prompts/skills/AGENTS.md:1-134]()

---

## 2. Action Tools: `skill_view` & `skill_entry`

The agent interacts with skills dynamically during execution turns using action tools defined in the interactive shell layer.

### Natural Language to Code Execution Bridge
The following diagram illustrates how natural language skill requests from user or model prompts resolve to code entities like `skill_view_tool`, `execute_skill_view_tool`, and `enter_skill`.

```mermaid
graph TD
    A["UserPromptOrModelTurn"] --> B["skill_view_tool"]
    B --> C["run_skill_view"]
    C --> D["execute_skill_view_tool"]
    D --> E{"ReferenceSpecified?"}
    E -- "Yes" --> F["_view_skill_reference"]
    E -- "No" --> G["enter_skill"]
    G --> H["SessionActiveSkillUpdate"]
    G --> I["QueueEntryMenuOrPrerequisites"]

    classDef default stroke:#000,fill:none;
```
Sources: `tools/interactive_shell/actions/skill_view.py:46-95`, `tools/interactive_shell/actions/skill_entry.py:40-50` [tools/interactive_shell/actions/skill_view.py:46-95]()

### Implementation of `skill_view`
The `skill_view_tool` is a read-only `RegisteredTool` (`[tools/interactive_shell/actions/skill_view.py:97-135]()`) that loads the full body of an action-agent skill by name from the skills index. 
- **Reference Loading:** If the `reference` argument is supplied (e.g., `references/metrics.md`), `_view_skill_reference` loads the target reference file directly without re-entering the skill or resetting active session scopes (`[tools/interactive_shell/actions/skill_view.py:22-43]()`).
- **Guidance Fallback:** If a skill name matches tool-attached guidance rather than a standalone markdown card, `_already_loaded_guidance` returns the associated tool descriptions (`[tools/interactive_shell/actions/skill_view.py:70-83]()`).

### Skill Entry and Menu Queuing
When `enter_skill` executes (`[tools/interactive_shell/actions/skill_entry.py()`]), it establishes the session's `active_skill`, evaluates prerequisite gates, and queues the skill's entry menu or demo selection list through `ask_user_choice` (`[tests/tools/interactive_shell/test_skill_entry.py:117-138]()`).

Sources: `tools/interactive_shell/actions/skill_view.py:1-139`, `tools/interactive_shell/actions/skill_entry.py:1-50`, `tests/tools/interactive_shell/test_skill_entry.py:1-187` [tools/interactive_shell/actions/skill_view.py:1-138]()

---

## 3. Prerequisite Gates & Success Criteria

Before a gated skill begins execution, the host checks that necessary integrations and credentials are active.

### Prerequisite Validation
`SKILL_PREREQUISITES` maps skill names to required `SkillPrerequisite` checks (`[config/constants/skill_prerequisites.py:30-65]()`). For example:
- `ANALYZING_GITHUB_CI_PERFORMANCE_SKILL_NAME` requires `GITHUB_REST_TOKEN_CHECK` (`[config/constants/skill_prerequisites.py:59]()`).
- `CONNECTING_SLACK_SKILL_NAME` requires `SLACK_CONNECTED_CHECK` (`[config/constants/skill_prerequisites.py:62]()`).

If a credential or integration is missing, the host intercepts execution, halts the skill workflow, and presents an interactive setup menu (`PREREQUISITE_MENU_TITLE`) offering options to configure the service locally, link via the OpenSRE app, or select a fallback skill (`[config/constants/skill_prerequisites.py:68-116]()`).

### Success Criteria Tracking
Every skill maintains verifiable success criteria defined in `SUCCESS_CRITERIA` (`[config/constants/skill_success.py:10-76]()`). Each criterion points to an observable tool return value or reply fact enclosed in backticks. The host appends these criteria to the agent prompt context via `success_section(name)` so the agent can evaluate whether its workflow objectives have been met (`[config/constants/skill_success.py:79-86]()`).

Sources: `config/constants/skill_prerequisites.py:1-158`, `config/constants/skill_success.py:1-87` [config/constants/skill_prerequisites.py:1-158]()

---

## 4. Declarative Tool Skill Guidance Attachment

Skills are not only loaded on-demand via `skill_view`; they can also attach declarative workflow guidance directly to registered tools.

### Guidance Loading and Formatting
The module `core/tool_framework/skill_guidance.py` parses and validates explicit `SKILL.md` files that declare a `tools:` list (`[core/tool_framework/skill_guidance.py:35-108]()`).
- `load_tool_skill_guidance` reads frontmatter, validates tool name references against the active tool catalog, and produces `SkillGuidance` objects (`[core/tool_framework/skill_guidance.py:55-108]()`).
- `format_tool_skill_guidance` wraps the content inside an XML-escaped `<tool_guidance>` block (`[core/tool_framework/skill_guidance.py:111-133]()`).

### Registry Integration Flow
The following diagram details how tool skill guidance flows from raw `SKILL.md` files through `load_tool_skill_guidance` and `apply_skill_guidance` into `_load_registry_snapshot`.

```mermaid
graph TD
    A["RawSKILLMarkdownFiles"] --> B["load_tool_skill_guidance"]
    B --> C["SkillGuidanceDataclass"]
    C --> D["apply_skill_guidance"]
    D --> E["_with_skill_guidance"]
    E --> F["_load_registry_snapshot"]
    F --> G["RegisteredToolWithWorkflowGuidance"]

    classDef default stroke:#000,fill:none;
```
Sources: `core/tool_framework/skill_guidance.py:55-108`, `tools/registry_skill_guidance.py:80-125`, `tools/registry.py:70-113` [core/tool_framework/skill_guidance.py:55-108]()

`apply_skill_guidance` iterates over discovered guidance files, checks budget limits (`_MAX_TOOL_SKILL_GUIDANCE_CHARS`), appends success criteria sections, and appends the instructions directly to matching tool descriptions (`[tools/registry_skill_guidance.py:80-125]()`).

Sources: `core/tool_framework/skill_guidance.py:1-134`, `tools/registry_skill_guidance.py:1-126`, `tools/registry.py:70-125`, `tests/core/tool_framework/test_skill_guidance.py:1-48` [core/tool_framework/skill_guidance.py:1-134]()

---

## 5. Skills Registry Publish / Pull Pipeline

To update agent instructions across distributed installations without shipping monolithic binary releases, OpenSRE utilizes a signed remote registry architecture (`[core/agent_harness/prompts/skills/AGENTS.md:76-91]()`).

- **Publishing (`opensre skills push`):** Transmits skill packages whose `metadata.version` exceeds the live release to the OpenSRE app, which signs an immutable release archive (`[core/agent_harness/prompts/skills/AGENTS.md:76-79]()`).
- **Background Pulling:** Host instances pull updates into `~/.opensre/skills/` in the background every five minutes via `infrastructure/skills_registry/` (`[core/agent_harness/prompts/skills/AGENTS.md:80-81]()`).
- **Cryptographic Verification:** Client binaries verify ECDSA P-256 signatures against `SKILLS_RELEASE_PUBLIC_KEYS` defined in `config/constants/skills.py` before accepting any skill release snapshot (`[core/agent_harness/prompts/skills/AGENTS.md:82-86]()`).

Sources: `core/agent_harness/prompts/skills/AGENTS.md:76-91` [core/agent_harness/prompts/skills/AGENTS.md:76-91]()

---

# Page: Sessions, Goals & Task Plans

# Sessions, Goals & Task Plans

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/tooling.py](config/constants/tooling.py)
- [core/agent_harness/prompts/AGENTS.md](core/agent_harness/prompts/AGENTS.md)
- [core/agent_harness/prompts/getting_started.py](core/agent_harness/prompts/getting_started.py)
- [core/agent_harness/prompts/skills/__init__.py](core/agent_harness/prompts/skills/__init__.py)
- [core/agent_harness/session/pending_offer.py](core/agent_harness/session/pending_offer.py)
- [core/agent_harness/session/persistence/contracts.py](core/agent_harness/session/persistence/contracts.py)
- [core/agent_harness/session/persistence/jsonl_repo.py](core/agent_harness/session/persistence/jsonl_repo.py)
- [core/agent_harness/session/persistence/jsonl_store.py](core/agent_harness/session/persistence/jsonl_store.py)
- [core/agent_harness/session/persistence/memory.py](core/agent_harness/session/persistence/memory.py)
- [core/agent_harness/session_goal/AGENTS.md](core/agent_harness/session_goal/AGENTS.md)
- [core/agent_harness/session_goal/continuation.py](core/agent_harness/session_goal/continuation.py)
- [core/agent_harness/session_goal/edit.py](core/agent_harness/session_goal/edit.py)
- [core/agent_harness/session_goal/evaluate.py](core/agent_harness/session_goal/evaluate.py)
- [core/agent_harness/session_goal/goal.py](core/agent_harness/session_goal/goal.py)
- [core/agent_harness/session_goal/judge.py](core/agent_harness/session_goal/judge.py)
- [core/agent_harness/session_goal/persist.py](core/agent_harness/session_goal/persist.py)
- [core/agent_harness/session_goal/progress.py](core/agent_harness/session_goal/progress.py)
- [core/agent_harness/session_goal/review_input.py](core/agent_harness/session_goal/review_input.py)
- [core/agent_harness/session_goal/run_until.py](core/agent_harness/session_goal/run_until.py)
- [core/agent_harness/spi/grounding.py](core/agent_harness/spi/grounding.py)
- [core/agent_harness/spi/session_goal.py](core/agent_harness/spi/session_goal.py)
- [core/agent_harness/spi/task_plan.py](core/agent_harness/spi/task_plan.py)
- [core/agent_harness/task_plan/__init__.py](core/agent_harness/task_plan/__init__.py)
- [core/agent_harness/task_plan/persist.py](core/agent_harness/task_plan/persist.py)
- [core/agent_harness/task_plan/plan.py](core/agent_harness/task_plan/plan.py)
- [core/agent_harness/task_plan/prompt.py](core/agent_harness/task_plan/prompt.py)
- [core/agent_harness/turns/plan_hooks.py](core/agent_harness/turns/plan_hooks.py)
- [integrations/github/tools/ci_repair_run/root_cause.py](integrations/github/tools/ci_repair_run/root_cause.py)
- [surfaces/cli/commands/remote_sync.py](surfaces/cli/commands/remote_sync.py)
- [surfaces/interactive_shell/command_registry/dispatch.py](surfaces/interactive_shell/command_registry/dispatch.py)
- [surfaces/interactive_shell/command_registry/remote_sync_cmds.py](surfaces/interactive_shell/command_registry/remote_sync_cmds.py)
- [surfaces/interactive_shell/command_registry/session_cmds/__init__.py](surfaces/interactive_shell/command_registry/session_cmds/__init__.py)
- [surfaces/interactive_shell/command_registry/session_cmds/goal.py](surfaces/interactive_shell/command_registry/session_cmds/goal.py)
- [surfaces/interactive_shell/command_registry/session_cmds/lifecycle.py](surfaces/interactive_shell/command_registry/session_cmds/lifecycle.py)
- [tests/cli/test_gateway_remote_sync.py](tests/cli/test_gateway_remote_sync.py)
- [tests/cli/test_remote_sync_command.py](tests/cli/test_remote_sync_command.py)
- [tests/core/agent_harness/prompts/skills/test_schedule.py](tests/core/agent_harness/prompts/skills/test_schedule.py)
- [tests/core/agent_harness/session/_lock_soak_worker.py](tests/core/agent_harness/session/_lock_soak_worker.py)
- [tests/core/agent_harness/session/test_jsonl_store_lock_soak.py](tests/core/agent_harness/session/test_jsonl_store_lock_soak.py)
- [tests/core/agent_harness/session/test_pending_offer.py](tests/core/agent_harness/session/test_pending_offer.py)
- [tests/core/agent_harness/session_goal/test_completion_evidence.py](tests/core/agent_harness/session_goal/test_completion_evidence.py)
- [tests/core/agent_harness/session_goal/test_evaluate.py](tests/core/agent_harness/session_goal/test_evaluate.py)
- [tests/core/agent_harness/session_goal/test_goal_and_run_until.py](tests/core/agent_harness/session_goal/test_goal_and_run_until.py)
- [tests/core/agent_harness/session_goal/test_judge.py](tests/core/agent_harness/session_goal/test_judge.py)
- [tests/core/agent_harness/session_goal/test_last_answer_carries_forward.py](tests/core/agent_harness/session_goal/test_last_answer_carries_forward.py)
- [tests/core/agent_harness/session_goal/test_persist.py](tests/core/agent_harness/session_goal/test_persist.py)
- [tests/core/agent_harness/session_goal/test_progress.py](tests/core/agent_harness/session_goal/test_progress.py)
- [tests/core/agent_harness/task_plan/test_persist.py](tests/core/agent_harness/task_plan/test_persist.py)
- [tests/core/agent_harness/task_plan/test_prompt.py](tests/core/agent_harness/task_plan/test_prompt.py)
- [tests/core/agent_harness/test_harness_api.py](tests/core/agent_harness/test_harness_api.py)
- [tests/core/agent_harness/test_turn_decision_trace.py](tests/core/agent_harness/test_turn_decision_trace.py)
- [tests/core/agent_harness/turns/test_plan_required_guard.py](tests/core/agent_harness/turns/test_plan_required_guard.py)
- [tests/filestorage/test_exclusions.py](tests/filestorage/test_exclusions.py)
- [tests/filestorage/test_remote_sync.py](tests/filestorage/test_remote_sync.py)
- [tests/filestorage/test_service_and_registry.py](tests/filestorage/test_service_and_registry.py)
- [tests/integrations/github/test_actions_run_window.py](tests/integrations/github/test_actions_run_window.py)
- [tests/integrations/test_scheduled_skill_runner.py](tests/integrations/test_scheduled_skill_runner.py)
- [tests/interactive_shell/command_registry/test_goal_cmd.py](tests/interactive_shell/command_registry/test_goal_cmd.py)
- [tests/interactive_shell/command_registry/test_goal_edit.py](tests/interactive_shell/command_registry/test_goal_edit.py)
- [tests/interactive_shell/sessions/test_store.py](tests/interactive_shell/sessions/test_store.py)
- [tests/interactive_shell/test_remote_sync_cmds.py](tests/interactive_shell/test_remote_sync_cmds.py)
- [tests/scheduler/test_loops.py](tests/scheduler/test_loops.py)
- [tests/scheduler/test_recurring_skill_acceptance.py](tests/scheduler/test_recurring_skill_acceptance.py)
- [tools/interactive_shell/actions/propose_scheduled_delivery.py](tools/interactive_shell/actions/propose_scheduled_delivery.py)
- [tools/interactive_shell/actions/update_plan.py](tools/interactive_shell/actions/update_plan.py)

</details>



This page details OpenSRE's session management, persistence architecture, multi-turn goal evaluation subsystem (`SessionGoal`), and execution task planning (`TaskPlan`). These components form the persistent runtime state layers in `core/agent_harness/`.

---

## 1. Session Lifecycle & `SessionCore`

OpenSRE manages agent execution across turns and restarts using `SessionCore` and `SessionManager` [tests/core/agent_harness/test_harness_api.py:32-34](). Sessions encapsulate history, runtime facts, user choices, goals, and task plans.

### Core Lifecycle Flow
1. **Creation**: Initialized via `open_session`, writing a versioned header to storage [core/agent_harness/session/persistence/jsonl_store.py:148-165]().
2. **Execution**: Turns append message records, tool calls, tool results, and sidecars to the active branch.
3. **Restoration**: `JsonlSessionRepo.load_session` reconstructs session state from disk by traversing parent-child entry pointers [core/agent_harness/session/persistence/jsonl_repo.py:63-122]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserStart["User starts session /type /new"]
        GoalSet["User sets /goal or task plan"]
    end

    subgraph "Code Entity Space"
        SM["SessionManager.for_session()"]
        SC["SessionCore Class"]
        Repo["JsonlSessionRepo.load_session()"]
        Store["JsonlSessionStore.open_session()"]
    end

    UserStart --> SM
    SM --> Store
    GoalSet --> SC
    Repo --> SC
```
*Sources: [tests/core/agent_harness/test_harness_api.py:32-34](), [core/agent_harness/session/persistence/jsonl_store.py:148-165](), [core/agent_harness/session/persistence/jsonl_repo.py:63-122]()*

---

## 2. JSONL Persistence Store & File Locking

The primary durability mechanism is an append-only **JSONL Tree Store** implemented by `JsonlSessionStore` [core/agent_harness/session/persistence/jsonl_store.py:76-87]().

### Store Characteristics
* **Append-Only Tree Structure**: Each entry includes an `id`, `parent_id`, `timestamp`, and `type` [core/agent_harness/session/persistence/jsonl_store.py:79-81]().
* **$O(1)$ Tip Cache**: Leaf IDs are cached in memory, keyed to file metadata `(mtime_ns, size)`, avoiding full file scans during active turns [core/agent_harness/session/persistence/jsonl_store.py:82-87]().
* **Cross-Process File Locking**: Optional synchronization via `FileLock` gated by `OPENSRE_SESSION_FILE_LOCK` prevents data corruption during multi-process scale-out [core/agent_harness/session/persistence/jsonl_store.py:34-40]().

| Lock Feature | Implementation Detail | Source File |
| :--- | :--- | :--- |
| **Timeout** | 10 seconds default (`_SESSION_LOCK_TIMEOUT_SECONDS`) | [core/agent_harness/session/persistence/jsonl_store.py:30-31]() |
| **Reentrancy** | Reentrant per-path `FileLock` management | [core/agent_harness/session/persistence/jsonl_store.py:96-101]() |
| **Telemetry** | Logs `session_file_lock_wait` and `session_file_lock_timeout` | [core/agent_harness/session/persistence/jsonl_store.py:131-140]() |
| **WAL Recovery** | `dangling_tool_intents()` inspects uncommitted tool actions | [core/agent_harness/session/persistence/jsonl_repo.py:17]() |

*Sources: [core/agent_harness/session/persistence/jsonl_store.py:30-101](), [core/agent_harness/session/persistence/jsonl_repo.py:17]*

---

## 3. Memory, Pending Choices & Offers

Sessions support non-blocking interactions via transient memory and structured offer objects.

* **In-Memory Store**: `InMemorySessionStore` provides an ephemeral backend mapping session identifiers to arrays of dictionaries for testing and embedded workflows [core/agent_harness/session/persistence/memory.py:16-20]().
* **Pending User Choices**: `PendingUserChoice` tracks questions awaiting user interactive input [tests/core/agent_harness/test_harness_api.py:111]().
* **Pending Schedule Offers**: `PendingScheduleOffer` manages deferred or scheduled execution triggers [tests/core/agent_harness/test_harness_api.py:110]().

*Sources: [core/agent_harness/session/persistence/memory.py:16-20](), [tests/core/agent_harness/test_harness_api.py:110-111]()*

---

## 4. `SessionGoal` Subsystem

`SessionGoal` governs multi-turn execution loops distinct from short-term ReAct goals [core/agent_harness/session_goal/goal.py:1-24]().

### Subsystem Modules & Flow
* **`run_until`**: Drives iterations via `run_until_session_goal` until the goal is achieved, impossible, cleared, or budgets exhaust [core/agent_harness/session_goal/run_until.py:1-12]().
* **`evaluate`**: Combines checklist ticks with tool execution evidence (`turn_has_session_goal_evidence`) [core/agent_harness/session_goal/evaluate.py:1-19]().
* **`judge`**: Independent cheap-model transcript analysis (`invoke_session_goal_judge`) returning `GOAL_REACHED`, `NOT_REACHED`, or `IMPOSSIBLE` [core/agent_harness/session_goal/judge.py:1-6]().
* **`progress` & `continuation`**: Format status lines and generate prompt overlays [core/agent_harness/session_goal/goal.py:18-20]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        GoalCmd["User executes /goal set <condition>"]
        ProgressDisplay["Render progress & check status"]
    end

    subgraph "Code Entity Space"
        RunUntil["run_until_session_goal()"]
        Evaluate["default_evaluate_session_goal()"]
        Judge["invoke_session_goal_judge()"]
        GoalObj["SessionGoal Class"]
    end

    GoalCmd --> RunUntil
    RunUntil --> GoalObj
    RunUntil --> Evaluate
    Evaluate --> Judge
    Evaluate --> ProgressDisplay
```
*Sources: [core/agent_harness/session_goal/run_until.py:1-12](), [core/agent_harness/session_goal/evaluate.py:1-19](), [core/agent_harness/session_goal/judge.py:1-6](), [core/agent_harness/session_goal/goal.py:1-24]*

---

## 5. Task Plan Subsystem

The task plan subsystem (`core/agent_harness/task_plan/`) maintains an in-session execution checklist via `TaskPlan` and `PlanStep` [core/agent_harness/task_plan/plan.py:83-107]().

### Plan Execution & Controls
* **Step Statuses**: Steps traverse `PENDING`, `IN_PROGRESS`, `COMPLETED`, and `BLOCKED` states [core/agent_harness/task_plan/plan.py:18-31]().
* **`update_plan`**: Tool enabling agents to rewrite steps, add explanations, and mark deliverables or verification gates [core/agent_harness/task_plan/plan.py:35-74]().
* **Plan Evidence & Hooks**: Hooks ensure plan validation and state retention across prompt compactions [core/agent_harness/turns/plan_hooks.py]().

*Sources: [core/agent_harness/task_plan/plan.py:18-107](), [core/agent_harness/turns/plan_hooks.py]*

---

# Page: LLM Clients & Provider Abstraction

# LLM Clients & Provider Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/llm.py](config/constants/llm.py)
- [config/llm_auth/__init__.py](config/llm_auth/__init__.py)
- [config/llm_auth/credentials.py](config/llm_auth/credentials.py)
- [config/llm_auth/provider_catalog.py](config/llm_auth/provider_catalog.py)
- [config/llm_credentials.py](config/llm_credentials.py)
- [config/llm_models.py](config/llm_models.py)
- [core/agent/react_loop.py](core/agent/react_loop.py)
- [core/context_budget.py](core/context_budget.py)
- [core/llm/AGENTS.md](core/llm/AGENTS.md)
- [core/llm/providers/openai_compat_providers.py](core/llm/providers/openai_compat_providers.py)
- [core/llm/providers/provider_registry.py](core/llm/providers/provider_registry.py)
- [core/llm/providers/vertex_ai.py](core/llm/providers/vertex_ai.py)
- [core/llm/shared/openai_responses.py](core/llm/shared/openai_responses.py)
- [core/llm/shared/usage.py](core/llm/shared/usage.py)
- [core/llm/transport_mode.py](core/llm/transport_mode.py)
- [core/llm/transports/sdk/agent_clients.py](core/llm/transports/sdk/agent_clients.py)
- [core/llm/transports/sdk/anthropic_cache.py](core/llm/transports/sdk/anthropic_cache.py)
- [core/llm/transports/sdk/llm_clients.py](core/llm/transports/sdk/llm_clients.py)
- [core/llm/types.py](core/llm/types.py)
- [core/llm_invoke_errors.py](core/llm_invoke_errors.py)
- [surfaces/cli/commands/auth.py](surfaces/cli/commands/auth.py)
- [surfaces/cli/wizard/local_llm/ollama.py](surfaces/cli/wizard/local_llm/ollama.py)
- [surfaces/interactive_shell/command_registry/model/ollama.py](surfaces/interactive_shell/command_registry/model/ollama.py)
- [surfaces/interactive_shell/command_registry/model/provider_models.py](surfaces/interactive_shell/command_registry/model/provider_models.py)
- [surfaces/interactive_shell/runtime/startup/first_turn_warmup.py](surfaces/interactive_shell/runtime/startup/first_turn_warmup.py)
- [surfaces/shared/llm_setup/azure_validation.py](surfaces/shared/llm_setup/azure_validation.py)
- [surfaces/shared/llm_setup/ollama.py](surfaces/shared/llm_setup/ollama.py)
- [surfaces/shared/llm_setup/validation.py](surfaces/shared/llm_setup/validation.py)
- [tests/cli/test_auth_command.py](tests/cli/test_auth_command.py)
- [tests/config/test_llm_auth.py](tests/config/test_llm_auth.py)
- [tests/config/test_llm_credentials.py](tests/config/test_llm_credentials.py)
- [tests/config/test_llm_models.py](tests/config/test_llm_models.py)
- [tests/core/agent/test_react_loop_spans.py](tests/core/agent/test_react_loop_spans.py)
- [tests/core/runtime/llm/test_agent_llm_client.py](tests/core/runtime/llm/test_agent_llm_client.py)
- [tests/core/runtime/llm/test_cache_marker_degradation.py](tests/core/runtime/llm/test_cache_marker_degradation.py)
- [tests/core/runtime/llm/test_cache_marker_fallback.py](tests/core/runtime/llm/test_cache_marker_fallback.py)
- [tests/core/runtime/test_llm_invoke_errors.py](tests/core/runtime/test_llm_invoke_errors.py)
- [tests/core/test_context_budget.py](tests/core/test_context_budget.py)
- [tests/interactive_shell/runtime/test_first_turn_warmup.py](tests/interactive_shell/runtime/test_first_turn_warmup.py)
- [tests/interactive_shell/test_ollama_model_switching.py](tests/interactive_shell/test_ollama_model_switching.py)
- [tests/shared/llm_setup/test_ollama.py](tests/shared/llm_setup/test_ollama.py)

</details>



## Purpose and Scope
This page documents the LLM client hierarchy and provider abstraction layer in `core/llm/` and related config packages. It covers SDK vs. LiteLLM transports, the provider registry (Anthropic, OpenAI, Azure, Bedrock, Vertex, Ollama, OpenAI-compatible), `AgentLLMClient` tool-calling contracts, context window budgeting, invocation error classification, retries, Anthropic cache markers, and `llm_auth` credential management.

---

## Architecture Overview

OpenSRE decouples conversational reasoning, task classification, and agentic tool-calling through two distinct client hierarchies:
- **`LLMClient` / `CliLLMClient`**: Single-turn text or JSON-structured responses for intent classification, root cause diagnosis, and prompt-based reasoning [core/llm/types.py:147-162]().
- **`AgentLLMClient`**: Multi-turn tool-calling clients driving the ReAct investigation loop [core/llm/types.py:108-138]().

Additionally, model execution tiers (roles) are mapped via configuration based on functional capabilities and cost:
- **Reasoning Model**: High-capacity inferences, root-cause diagnosis, claim validation (e.g., Claude Opus, GPT-5.6-Sol, Gemini Pro) [core/llm/types.py:40-46]().
- **Toolcall Model**: Lightweight, low-latency models specialized for tool selection and argument parsing (e.g., Claude Haiku, GPT-5.4-Mini, Gemini Flash) [core/llm/types.py:40-46]().

### Natural Language to Code Entity Mapping: Clients & Providers

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'I want to use Claude via AWS Bedrock'"]
        B["'I need structured output parsing for classification'"]
        C["'I want to run a local Ollama model'"]
        D["'I want to route through LiteLLM proxy'"]
    end

    subgraph "Code Entity Space (Clients)"
        A --> A1["BedrockAgentClient"]
        B --> B1["StructuredOutputClient"]
        C --> C1["OpenAILLMClient"]
        D --> D1["LiteLLMCompletion"]
        
        A1["BedrockAgentClient\n(core/llm/transports/sdk/agent_clients.py:75-125)"]
        B1["StructuredOutputClient\n(core/llm/shared/structured_output.py:20)"]
        C1["OpenAILLMClient\n(core/llm/transports/sdk/llm_clients.py:130)"]
        D1["litellm.completion\n(core/llm/transports/litellm/clients.py:35)"]
    end
```

Sources: [core/llm/transports/sdk/agent_clients.py:75-125](), [core/llm/transports/sdk/llm_clients.py:130](), [core/llm/types.py:40-46]()

---

## The Client Hierarchies

### 1. Standard `LLMClient` and Structured Output

Managed via SDK non-agent clients supporting reasoning, classification, and structured Pydantic output tiers [core/llm/transports/sdk/llm_clients.py:1-5]().

| Class | Provider Supported | Implementation Notes |
| :--- | :--- | :--- |
| `AnthropicLLMClient` | Anthropic (Default) | Uses official Anthropic SDK, supports prompt caching [core/llm/transports/sdk/llm_clients.py:16-22]() |
| `OpenAILLMClient` | OpenAI, OpenRouter, Gemini, DeepSeek | OpenAI v1-compatible endpoint wrappers [core/llm/transports/sdk/llm_clients.py:24-30]() |
| `BedrockLLMClient` | Amazon Bedrock | AWS region and IAM / boto3 chaining [core/llm/transports/sdk/llm_clients.py:14-15]() |
| `CLIBackedLLMClient` | Local CLI tools (Claude Code, Codex, etc.) | Subprocess integration via `integrations/llm_cli/runner.py` [core/llm/types.py:148-162]() |

### 2. `AgentLLMClient` Tool-Calling Protocol

The ReAct loop depends on `AgentLLMClient`, exposing only `tool_schemas` and `invoke` [core/llm/types.py:108-138]().

| Class | Provider | Description |
| :--- | :--- | :--- |
| `AnthropicAgentClient` | Anthropic | Native tool calling with prompt-caching markers on system prompt and tools [core/llm/transports/sdk/agent_clients.py:75-85]() |
| `OpenAIAgentClient` | OpenAI / OpenAI-compatible | Normalizes tools to OpenAI `function` specs, handles JSON tool execution [core/llm/transports/sdk/agent_clients.py:328]() |
| `BedrockAgentClient` | AWS Bedrock | Subclasses Anthropic client, wrapping boto3/Bedrock runtime authentication [core/llm/transports/sdk/agent_clients.py:245]() |

---

### Natural Language to Code Entity Mapping: Budget & Auth

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Is the context window about to overflow?'"]
        B["'My Anthropic API key is rejected or missing'"]
        C["'Did the LLM call fail due to rate limits?'"]
    end

    subgraph "Code Entity Space (Runtime & Guardrails)"
        A --> A1["enforce_context_budget"]
        B --> B1["classify_llm_provider_failure"]
        C --> C1["rate_limit_sleep_seconds"]
        
        A1["enforce_context_budget\n(core/context_budget.py:200)"]
        B1["classify_llm_provider_failure\n(core/llm_invoke_errors.py:178)"]
        C1["rate_limit_sleep_seconds\n(core/llm/shared/llm_retry.py:19)"]
    end
```

Sources: [core/context_budget.py:200](), [core/llm_invoke_errors.py:178](), [core/llm/shared/llm_retry.py:19]()

---

## Transport Modes: SDK vs. LiteLLM

OpenSRE supports two runtime transports for hosted models:
1. **Native SDK (Default):** Directly invokes vendor Python libraries (`anthropic`, `openai`, `boto3`). Enables advanced vendor capabilities such as Anthropic ephemeral prompt caching [core/llm/transports/sdk/anthropic_cache.py:1-10]().
2. **LiteLLM:** Routes requests through LiteLLM. Mandatory for Azure OpenAI and optional for custom API gateways, normalizing tool-calling schemas via `litellm.completion()` [core/llm/transports/litellm/clients.py:35-50]().

Sources: [core/llm/transports/sdk/anthropic_cache.py:1-10](), [core/llm/transports/litellm/clients.py:35-50]()

---

## Context Budget & Cache Optimization

To prevent token overflows during long investigations, OpenSRE dynamically budgets and trims conversation transcripts.

- **Ceiling Calculation:** `context_budget_ceiling_for_model()` inspects model substrings (e.g., `gpt-5.6`, `gemini`, `claude`) to establish window ceilings, reserving a 16,000-token response headroom [core/context_budget.py:199-210]().
- **Eviction Strategy:** `enforce_context_budget()` prunes duplicate or older tool exchanges (evicting results and stubbing payloads with `EVICTED_TOOL_RESULT_TEXT`) while preserving pinned seed messages marked with `_opensre_seed` [core/context_budget.py:52-198]().
- **Anthropic Cache Markers:** `AnthropicAgentClient` sets ephemeral cache breakpoint flags on system messages and tool schemas to optimize repeat turns [core/llm/transports/sdk/agent_clients.py:75-85]().

### LLM Request Pipeline

```mermaid
sequenceDiagram
    participant Loop as ReactLoop
    participant Client as AgentLLMClient
    participant Budget as ContextBudget
    participant Provider as Provider API

    Loop->>Client: invoke(messages, tools, system)
    Client->>Budget: enforce_context_budget(messages, tools)
    Budget-->>Client: trimmed_messages (evicted/deduplicated)
    Client->>Provider: API call with cache markers / tool specs
    Provider-->>Client: AgentLLMResponse (usage, tokens, tool_calls)
    Client-->>Loop: Response payload
```

Sources: [core/agent/react_loop.py:23-40](), [core/context_budget.py:200-260](), [core/llm/transports/sdk/agent_clients.py:167-192]()

---

## Retries and Invoke Error Classification

LLM invocations encounter transient network drops, rate limits (HTTP 429), and authentication faults.

- **Retry Policies:** Transients (HTTP 5xx, timeouts, and `RateLimitError`) trigger exponential backoff handled by `rate_limit_sleep_seconds()` and retry loops up to `_RETRY_MAX_ATTEMPTS` [core/llm/shared/llm_retry.py:1-50]().
- **Error Classification:** `classify_llm_provider_failure()` maps raw exception messages into structured `ProviderFailureKind` categories (`MISSING_KEY`, `REJECTED_KEY`, `QUOTA`, `NOT_CONFIGURED`, `PROVIDER_ERROR`) [core/llm_invoke_errors.py:110-187]().
- **Timeouts:** CLI and HTTP timeouts are intercepted via `_looks_like_timeout()` and `is_cli_timeout_error()` to surface actionable remediation advice [core/llm_invoke_errors.py:33-90]().

Sources: [core/llm_invoke_errors.py:33-187](), [core/llm/shared/llm_retry.py:1-50]()

---

## LLM Auth & Credential System

Credentials are resolved dynamically per request to avoid leaks in logs or prompt transcripts.

- **Resolution Hierarchy:** `resolve_for_request(provider)` evaluates environment variables, fallback records in local settings stores (`~/.opensre/credentials.json`), and ambient platform credentials [config/llm_auth/credentials.py:1-90]().
- **Ambient Probes:** Built-in probes validate Google Application Default Credentials (ADC) for Vertex AI and AWS SDK credential chains for Bedrock without triggering full LLM inference [config/llm_auth/credentials.py:113-170]().
- **Constants:** Provider environment variables and URL normalizers are centralized in `config/constants/llm.py` to prevent cyclic dependencies [config/constants/llm.py:1-120]().

Sources: [config/constants/llm.py:1-120](), [config/llm_auth/credentials.py:1-170]()

---

# Page: State, Messages & Token Accounting

# State, Messages & Token Accounting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agent/provider_hooks.py](core/agent/provider_hooks.py)
- [core/agent/run_io.py](core/agent/run_io.py)
- [core/agent_harness/accounting/token_accounting.py](core/agent_harness/accounting/token_accounting.py)
- [core/agent_harness/accounting/token_usage.py](core/agent_harness/accounting/token_usage.py)
- [core/agent_harness/turns/goal_review.py](core/agent_harness/turns/goal_review.py)
- [core/agent_harness/turns/transcript_compaction.py](core/agent_harness/turns/transcript_compaction.py)
- [core/agent_harness/turns/turn_results.py](core/agent_harness/turns/turn_results.py)
- [core/agent_harness/turns/work_outcome.py](core/agent_harness/turns/work_outcome.py)
- [core/messages/__init__.py](core/messages/__init__.py)
- [core/messages/message_mapper.py](core/messages/message_mapper.py)
- [core/messages/provider_adapters.py](core/messages/provider_adapters.py)
- [core/messages/runtime_message_types.py](core/messages/runtime_message_types.py)
- [core/provider.py](core/provider.py)
- [core/state/README.md](core/state/README.md)
- [core/state/__init__.py](core/state/__init__.py)
- [core/state/agent_state.py](core/state/agent_state.py)
- [core/state/transcript_window.py](core/state/transcript_window.py)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [integrations/github/client.py](integrations/github/client.py)
- [integrations/github/rate_limit.py](integrations/github/rate_limit.py)
- [integrations/github/tools/ci_analytics/failure.py](integrations/github/tools/ci_analytics/failure.py)
- [tests/README.md](tests/README.md)
- [tests/core/agent/orchestration/test_conversation_window.py](tests/core/agent/orchestration/test_conversation_window.py)
- [tests/core/agent/test_turn_snapshot_runtime_request.py](tests/core/agent/test_turn_snapshot_runtime_request.py)
- [tests/core/agent_harness/test_goal_review_structured.py](tests/core/agent_harness/test_goal_review_structured.py)
- [tests/core/agent_harness/turns/test_transcript_compaction.py](tests/core/agent_harness/turns/test_transcript_compaction.py)
- [tests/core/agent_harness/turns/test_work_outcome.py](tests/core/agent_harness/turns/test_work_outcome.py)
- [tests/core/state/test_agent_state.py](tests/core/state/test_agent_state.py)
- [tests/core/test_agent_hooks.py](tests/core/test_agent_hooks.py)
- [tests/core/test_agent_mixins.py](tests/core/test_agent_mixins.py)
- [tests/integrations/github/test_rate_limit.py](tests/integrations/github/test_rate_limit.py)
- [tests/integrations/test_github_client.py](tests/integrations/test_github_client.py)

</details>



## Purpose and Scope
This section details the runtime subsystems responsible for managing conversation state, mapping vendor-neutral messages to provider-specific adapters, tracking token consumption, and evaluating turn outcomes and goal reviews. These mechanisms reside primarily within `core/state/`, `core/messages/`, and the accounting/turns modules under `core/agent_harness/` [core/state/README.md:1-9](), [core/agent_harness/turns/turn_results.py:1-7]()].

---

## 1. Agent State & Transcript Compaction

The `core/state/` package maintains provider-agnostic conversation state carried across agent turns [core/state/README.md:1-4](). It separates cross-turn transcripts (`MutableAgentState`), recorded tool outcomes (`TurnEvidence`), and history compaction strategies (`transcript_window.py`) [core/state/README.md:10-17]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Cross-Turn Conversation History"]
        B["Transcript Window & Token Budget"]
        C["Completed Turn Evidence"]
    end

    subgraph "Code Entity Space"
        D["core/state/agent_state.py: MutableAgentState"]
        E["core/state/transcript_window.py: windowing & compaction"]
        F["core/state/agent_state.py: TurnEvidence"]
    end

    A --> D
    B --> E
    C --> F

    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
    style F fill:none,stroke:#333,stroke-width:2px
```
*Sources: [core/state/README.md:1-45](), [core/state/agent_state.py:1-50](), [core/state/transcript_window.py:1-60]()*

`MutableAgentState` stores the active session messages and orchestrates compaction when transcripts exceed context thresholds.

Sources: [core/state/README.md:1-45](), [core/state/agent_state.py:1-50](), [core/state/transcript_window.py:1-60]()

---

## 2. Message Mapping & Provider Adapters

The `core/messages/` package translates internal agent message models into provider-specific payloads and vice-versa [core/messages/__init__.py:1-10](), [core/messages/message_mapper.py:1-40](), [core/messages/provider_adapters.py:1-50]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Runtime Message"]
        B["Provider-Specific API Payload"]
    end

    subgraph "Code Entity Space"
        C["core/messages/runtime_message_types.py: RuntimeMessage"]
        D["core/messages/message_mapper.py: MessageMapper"]
        E["core/messages/provider_adapters.py: ProviderAdapter"]
    end

    A --> C
    C --> D
    D --> E
    E --> B

    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
```
*Sources: [core/messages/__init__.py:1-20](), [core/messages/runtime_message_types.py:1-40](), [core/messages/message_mapper.py:1-50](), [core/messages/provider_adapters.py:1-60]()*

`MessageMapper` standardizes inbound and outbound structures across Anthropic, OpenAI, and other LiteLLM-backed targets, whereas `ProviderAdapter` handles wire-format constraints.

Sources: [core/messages/__init__.py:1-20](), [core/messages/runtime_message_types.py:1-40](), [core/messages/message_mapper.py:1-50](), [core/messages/provider_adapters.py:1-60]()

---

## 3. Token Accounting & Turn Results

Session-scoped token tracking and structured turn outcomes are managed via `core/agent_harness/accounting/token_accounting.py` and `core/agent_harness/turns/turn_results.py` [core/agent_harness/accounting/token_accounting.py:1-15](), [core/agent_harness/turns/turn_results.py:1-15]().

- **`estimate_tokens(text)`**: Approximates token usage using a characters-per-token heuristic (`_CHARS_PER_TOKEN = 4`) when exact provider counts are omitted [core/agent_harness/accounting/token_accounting.py:22-55]().
- **`record_llm_turn(...)` / `record_provider_usage(...)`**: Accumulates input, output, and cache read tokens against session tracking objects [core/agent_harness/accounting/token_accounting.py:111-172]().
- **`ToolCallingTurnResult` & `TurnResult`**: Captures facts-only metrics for an agent turn, including execution counts, stop reasons, cancellation state (`FINAL_INTENT_CANCELLED`), and token summaries [core/agent_harness/turns/turn_results.py:24-75]().

Sources: [core/agent_harness/accounting/token_accounting.py:1-177](), [core/agent_harness/turns/turn_results.py:1-82]()

---

## 4. Work Outcomes & Goal Review

To prevent premature termination when tool executions fail or require manual intervention, the harness implements rigorous work outcome classifiers and ReAct goal reviewers [core/agent_harness/turns/work_outcome.py:1-15](), [core/agent_harness/turns/goal_review.py:1-30]().

- **`ExecutedToolOutcome`**: Records finished tool calls (`name`, `arguments`, `is_error`, `details`) to inspect whether actual work succeeded [core/agent_harness/turns/work_outcome.py:27-36]().
- **`last_work_tool_failed(...)`**: Inspects whether the final non-bookkeeping tool call resulted in an error or unclassified failure, forcing the turn loop to remain open [core/agent_harness/turns/work_outcome.py:78-81]().
- **`last_work_needs_setup(...)`**: Detects whether a tool failure corresponds to a missing integration credential or setup command (e.g., `tool_unavailable` with a `setup_command`), allowing safe exit to setup wizards [core/agent_harness/turns/work_outcome.py:119-130]().
- **`build_goal_reviewer(...)` & `build_gather_goal_reviewer(...)`**: Constructs `Goal` verifiers that reject premature completion when task plans remain incomplete or information-gathering turns stop at schema discovery without executing live metric queries [core/agent_harness/turns/goal_review.py:35-101](), [tests/core/agent_harness/test_goal_review_structured.py:92-106]().

Sources: [core/agent_harness/turns/work_outcome.py:1-157](), [core/agent_harness/turns/goal_review.py:1-165](), [tests/core/agent_harness/turns/test_work_outcome.py:1-192](), [tests/core/agent_harness/test_goal_review_structured.py:1-180]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [config/constants/github.py](config/constants/github.py)
- [core/agent_harness/prompts/skills/_template/SKILL_TEMPLATE.md](core/agent_harness/prompts/skills/_template/SKILL_TEMPLATE.md)
- [core/agent_harness/prompts/skills/content/body.py](core/agent_harness/prompts/skills/content/body.py)
- [core/tool_framework/skill_guidance.py](core/tool_framework/skill_guidance.py)
- [docs/custom.css](docs/custom.css)
- [docs/daily-updates/2026-04-28.mdx](docs/daily-updates/2026-04-28.mdx)
- [docs/daily-updates/2026-04-29.mdx](docs/daily-updates/2026-04-29.mdx)
- [docs/daily-updates/2026-04-30.mdx](docs/daily-updates/2026-04-30.mdx)
- [docs/daily-updates/2026-05-01.mdx](docs/daily-updates/2026-05-01.mdx)
- [docs/daily-updates/2026-05-02.mdx](docs/daily-updates/2026-05-02.mdx)
- [docs/daily-updates/2026-05-03.mdx](docs/daily-updates/2026-05-03.mdx)
- [docs/daily-updates/2026-05-04.mdx](docs/daily-updates/2026-05-04.mdx)
- [docs/daily-updates/2026-05-05.mdx](docs/daily-updates/2026-05-05.mdx)
- [docs/daily-updates/overview.mdx](docs/daily-updates/overview.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/index.mdx](docs/index.mdx)
- [docs/sidebar.css](docs/sidebar.css)
- [infrastructure/terminal/spinner_frames.py](infrastructure/terminal/spinner_frames.py)
- [integrations/github/tools/ci_health_scan/tool.py](integrations/github/tools/ci_health_scan/tool.py)
- [tests/cli/test_ask_progress.py](tests/cli/test_ask_progress.py)
- [tests/core/agent/orchestration/test_skill_view_tool.py](tests/core/agent/orchestration/test_skill_view_tool.py)
- [tests/core/agent/test_tool_registry.py](tests/core/agent/test_tool_registry.py)
- [tests/core/agent_harness/prompts/test_skill_success_criteria.py](tests/core/agent_harness/prompts/test_skill_success_criteria.py)
- [tests/core/tool_framework/test_skill_guidance.py](tests/core/tool_framework/test_skill_guidance.py)
- [tests/infrastructure/terminal/test_spinner_frames.py](tests/infrastructure/terminal/test_spinner_frames.py)
- [tests/tools/test_github_ci_health_scan.py](tests/tools/test_github_ci_health_scan.py)
- [tests/tools/test_registry.py](tests/tools/test_registry.py)
- [tests/tools/test_registry_skill_guidance.py](tests/tools/test_registry_skill_guidance.py)
- [tests/tools/test_telemetry.py](tests/tools/test_telemetry.py)
- [tools/registry.py](tools/registry.py)
- [tools/registry_discovery.py](tools/registry_discovery.py)
- [tools/registry_skill_guidance.py](tools/registry_skill_guidance.py)

</details>



OpenSRE features a library of investigation and automation tools designed to retrieve telemetry across cloud platforms, databases, observability suites, and code repositories. These tools serve as the agent's actionable capabilities, enabling it to verify hypotheses by querying logs, metrics, traces, and infrastructure state.

The tool system manages auto-discovery, static descriptor indexing, skill guidance attachment, parameter extraction, and execution contracts [tools/registry.py:1-161](), [core/tool/contracts.py:13-155]().

---

### Tool Execution and Discovery Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLMPromptRequest"] --> B["AgentHarnessRunTurn"]
    end

    subgraph "Code Entity Space"
        B --> C["DefaultToolProvider"]
        C --> D["_load_registry_snapshot"]
        D --> E["collect_registered_tools_from_module"]
        E --> F["RegisteredTool.run"]
        F --> G["BaseToolOrDecoratedFunction"]
    end
```

- The agent plans tool usage in natural language, translated into a structured tool call by the LLM.
- The call is dispatched through `DefaultToolProvider` to a `RegisteredTool` [core/agent_harness/tools/tool_provider.py:39-44]().
- `RegisteredTool.run()` wraps either a function decorated with `@tool` or a subclass of `BaseTool` [core/tool/contracts.py:13-14]().

**Sources:** [core/agent_harness/tools/tool_provider.py:39-184](), [tools/registry.py:70-113](), [tools/registry_discovery.py:27-97](), [core/tool/contracts.py:13-55]()

---

## Tool Surface and Skill Guidance Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AgentToolSelectionContract"] --> B["PromptEnvelopeInjection"]
    end

    subgraph "Code Entity Space"
        B --> C["_load_surface_snapshot"]
        C --> D["build_descriptor_index"]
        D --> E["apply_skill_guidance"]
        E --> F["load_tool_skill_guidance"]
        F --> G["RegisteredToolSkillGuidance"]
    end
```

- Tools are surfaced via `_load_surface_snapshot()` which leverages static descriptor indexing in `tools/registry_index.py` or full dynamic discovery [tools/registry.py:120-161]().
- Workflow guidance (`SKILL.md`) is loaded via `load_tool_skill_guidance()` and attached to discovered tools through `apply_skill_guidance()` [core/tool_framework/skill_guidance.py:55-108](), [tools/registry_skill_guidance.py:80-125]().

**Sources:** [tools/registry.py:120-161](), [tools/registry_index.py:1-100](), [core/tool_framework/skill_guidance.py:55-108](), [tools/registry_skill_guidance.py:80-125]()

---

## Tool Families & Child Pages

The tool system is organized into major functional families, detailed in the following child sections:

- **3.1 Tool Registry & Development Patterns**: Covers `tools/registry.py`, `registry_discovery.py`, and `registry_index.py`, auto-discovery across `INTEGRATION_TOOL_PACKAGES`, `RegisteredTool` vs `BaseTool`, parameter schemas, skill guidance attachment, and failure telemetry. For details, see [Tool Registry & Development Patterns](#3.1).
- **3.2 Interactive Shell Action Tools**: Covers primitives in `tools/interactive_shell/` including `shell_run`, subprocess execution, risk classification, execution gates, `slash_invoke`, `ask_choice`, `update_plan`, and CLI command runners. For details, see [Interactive Shell Action Tools](#3.2).
- **3.3 System Tools & Local Agent Fleet**: Covers sandboxed Python execution, fleet monitoring of local coding agents, meters, pricing, lifecycle, agent memory, work items, scheduled loops, and git workspace scans in `tools/system/`. For details, see [System Tools & Local Agent Fleet](#3.3).
- **3.4 Observability & Cloud Tools**: Covers monitoring platforms (Grafana, Datadog, CloudWatch, Honeycomb, Coralogix, OpenSearch, OpenObserve, Signoz, VictoriaLogs, Splunk, New Relic, Groundcover, Sentry) and AWS tools (EKS, Lambda, S3, EC2, ELB, CloudTrail, SQS, RDS). For details, see [Observability & Cloud Tools](#3.4).
- **3.5 Database, Workflow & Incident Tools**: Covers databases (PostgreSQL, MySQL, MariaDB, MongoDB, ClickHouse, Redis, Snowflake, Azure SQL, Supabase, Kafka, RabbitMQ) and workflow/incident platforms (Prefect, Airflow, Dagster, Temporal, Jenkins, ArgoCD, Helm, Vercel, Railway, Yandex Cloud, PagerDuty, OpsGenie, Jira, Trello, ServiceNow). For details, see [Database, Workflow & Incident Tools](#3.5).
- **3.6 GitHub Tooling & CI Automation**: Covers the GitHub integration surface, client rate limiting, repository, action, file, and commit tools, MCP bridge, and the CI repair/analytics automation suites. For details, see [GitHub Tooling & CI Automation](#3.6).

**Sources:** [tools/registry.py:1-161](), [tools/registry_discovery.py:27-97](), [core/tool/contracts.py:13-155]()

---

# Page: Tool Registry & Development Patterns

# Tool Registry & Development Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/actions/detect-source/action.yml](.github/actions/detect-source/action.yml)
- [.github/ci/pytest-file-durations.json](.github/ci/pytest-file-durations.json)
- [.github/codeql/codeql-pr-config.yml](.github/codeql/codeql-pr-config.yml)
- [config/constants/github.py](config/constants/github.py)
- [core/agent_harness/prompts/skills/_template/SKILL_TEMPLATE.md](core/agent_harness/prompts/skills/_template/SKILL_TEMPLATE.md)
- [core/agent_harness/prompts/skills/content/body.py](core/agent_harness/prompts/skills/content/body.py)
- [core/agent_harness/prompts/skills/onboarding-github-ci/test_onboarding_workflow.py](core/agent_harness/prompts/skills/onboarding-github-ci/test_onboarding_workflow.py)
- [core/agent_harness/turns/action_dedup.py](core/agent_harness/turns/action_dedup.py)
- [core/domain/types/tools.py](core/domain/types/tools.py)
- [core/llm/transports/litellm/clients.py](core/llm/transports/litellm/clients.py)
- [core/tool/execution.py](core/tool/execution.py)
- [core/tool_framework/skill_guidance.py](core/tool_framework/skill_guidance.py)
- [docs/custom.css](docs/custom.css)
- [docs/daily-updates/2026-04-28.mdx](docs/daily-updates/2026-04-28.mdx)
- [docs/daily-updates/2026-04-29.mdx](docs/daily-updates/2026-04-29.mdx)
- [docs/daily-updates/2026-04-30.mdx](docs/daily-updates/2026-04-30.mdx)
- [docs/daily-updates/2026-05-01.mdx](docs/daily-updates/2026-05-01.mdx)
- [docs/daily-updates/2026-05-02.mdx](docs/daily-updates/2026-05-02.mdx)
- [docs/daily-updates/2026-05-03.mdx](docs/daily-updates/2026-05-03.mdx)
- [docs/daily-updates/2026-05-04.mdx](docs/daily-updates/2026-05-04.mdx)
- [docs/daily-updates/2026-05-05.mdx](docs/daily-updates/2026-05-05.mdx)
- [docs/daily-updates/overview.mdx](docs/daily-updates/overview.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/index.mdx](docs/index.mdx)
- [docs/sidebar.css](docs/sidebar.css)
- [infrastructure/terminal/spinner_frames.py](infrastructure/terminal/spinner_frames.py)
- [integrations/github/tools/ci_health_scan/tool.py](integrations/github/tools/ci_health_scan/tool.py)
- [tests/ci_sharding.py](tests/ci_sharding.py)
- [tests/cli/test_ask_progress.py](tests/cli/test_ask_progress.py)
- [tests/core/agent/orchestration/test_duplicate_action_guard.py](tests/core/agent/orchestration/test_duplicate_action_guard.py)
- [tests/core/agent/orchestration/test_skill_view_tool.py](tests/core/agent/orchestration/test_skill_view_tool.py)
- [tests/core/agent/test_tool_registry.py](tests/core/agent/test_tool_registry.py)
- [tests/core/agent_harness/prompts/test_skill_success_criteria.py](tests/core/agent_harness/prompts/test_skill_success_criteria.py)
- [tests/core/runtime/llm/test_litellm_compat.py](tests/core/runtime/llm/test_litellm_compat.py)
- [tests/core/tool/test_execution.py](tests/core/tool/test_execution.py)
- [tests/core/tool_framework/test_skill_guidance.py](tests/core/tool_framework/test_skill_guidance.py)
- [tests/github_ci/test_ci_sharding.py](tests/github_ci/test_ci_sharding.py)
- [tests/github_ci/test_empty_collection_guard.py](tests/github_ci/test_empty_collection_guard.py)
- [tests/github_ci/test_pr_pipeline_slo.py](tests/github_ci/test_pr_pipeline_slo.py)
- [tests/github_ci/test_removed_architecture_references.py](tests/github_ci/test_removed_architecture_references.py)
- [tests/infrastructure/terminal/test_spinner_frames.py](tests/infrastructure/terminal/test_spinner_frames.py)
- [tests/packaging/test_windows_boot_import_safety.py](tests/packaging/test_windows_boot_import_safety.py)
- [tests/quality/test_no_umbrella_names.py](tests/quality/test_no_umbrella_names.py)
- [tests/quality/umbrella_names_allowlist.txt](tests/quality/umbrella_names_allowlist.txt)
- [tests/tools/selection/__init__.py](tests/tools/selection/__init__.py)
- [tests/tools/selection/test_tool_selection.py](tests/tools/selection/test_tool_selection.py)
- [tests/tools/test_github_ci_health_scan.py](tests/tools/test_github_ci_health_scan.py)
- [tests/tools/test_registry.py](tests/tools/test_registry.py)
- [tests/tools/test_registry_skill_guidance.py](tests/tools/test_registry_skill_guidance.py)
- [tests/tools/test_telemetry.py](tests/tools/test_telemetry.py)
- [tests/tools/test_tool_selection_contracts.py](tests/tools/test_tool_selection_contracts.py)
- [tests/utils/tracked_sources.py](tests/utils/tracked_sources.py)
- [tools/registry.py](tools/registry.py)
- [tools/registry_discovery.py](tools/registry_discovery.py)
- [tools/registry_index.py](tools/registry_index.py)
- [tools/registry_skill_guidance.py](tools/registry_skill_guidance.py)

</details>



OpenSRE provides a dynamically extensible tool system with over 90 investigation and action tools. These tools are automatically discovered, registered, surfaced, and executed across the agent harness and interactive shell. This page details the internal implementation of the tool registry (`tools/registry.py`, `tools/registry_discovery.py`, and `tools/registry_index.py`), development idioms (`RegisteredTool` vs `BaseTool`), tool surfaces, parameter schemas, declarative skill guidance attachment, tool selection contracts, and failure telemetry.

---

## Tool Discovery & Registry Architecture

OpenSRE’s tool registry automatically discovers tools by crawling the core `tools` package and vendor integration packages defined in `INTEGRATION_TOOL_PACKAGES`.

### Discovery Lifecycle

1. **Package Iteration**: `registry_discovery.py` enumerates module names under the `tools` package and registered integration packages, filtering out internal modules (starting with `_`) and test files [tools/registry_discovery.py:10-30]().
2. **Candidate Collection**: The registry uses `inspect.getmembers(module)` to identify tool candidates. A candidate is accepted if it has the `REGISTERED_TOOL_ATTR` set by the `@tool` decorator or if it is an instance/subclass of `BaseTool` [tools/registry_discovery.py:35-60](), [core/tool/contracts.py:100-115]().
3. **Static Indexing & Freezing**: To avoid expensive imports during startup, `registry_index.py` maintains a static descriptor index mapping tool names to their import paths and target surfaces. In PyInstaller frozen builds where AST scanning fails, the build pipeline bakes this descriptor index directly into the binary [tools/registry.py:135-140]().
4. **Snapshot Caching**: The facade module `tools.registry` uses `@lru_cache` to cache full snapshots, surface-filtered snapshots, and tool maps for efficient runtime lookup [tools/registry.py:70-160]().

```mermaid
graph TD
  subgraph "Code Entity Space"
    A["@tool function in module"] --> B["RegisteredTool Object"]
    C["BaseTool subclass in integration"] --> B
    B --> D["registry_discovery.collect_registered_tools_from_module()"]
  end

  subgraph "Registry Facade (tools/registry.py)"
    D --> E["_load_registry_snapshot()"]
    E --> F["_load_surface_snapshot(surface)"]
    F --> G["apply_skill_guidance()"]
  end

  subgraph "Natural Language Space (LLM)"
    H["JSON Schema Tool Definition"]
    I["LLM Planner / ReAct Loop"]
  end

  G --> H
  H --> I
```
Sources: [core/tool/contracts.py:100-150](), [tools/registry.py:70-160](), [tools/registry_discovery.py:20-60]()

---

## Development Patterns: RegisteredTool vs BaseTool

OpenSRE supports two primary idioms for authoring agent tools: the functional `@tool` decorator and the object-oriented `BaseTool` class. Both compile down to the unified `RegisteredTool` runtime contract [tests/tools/test_registry.py:90-159]().

### 1. Functional Decorator (`@tool`)
The preferred pattern for single-file and integration tools is the `@tool` decorator [core/tool_framework/tool_decorator.py:20-80]().
* **Inferred Schemas**: When `input_schema` is omitted, `inspect.signature` analyzes type hints and docstrings to automatically generate a JSON schema with required fields [tests/tools/test_registry.py:36-88]().
* **Metadata Declarations**: Developers specify execution metadata such as `source` (e.g., `grafana`, `github`), `surfaces` tuple, and `display_name` [tests/tools/test_registry.py:39-45]().

### 2. Object-Oriented (`BaseTool`)
For complex tools requiring internal state, shared helpers, or explicit lifecycle hooks, developers subclass `BaseTool` [core/tool/contracts.py:45-95]().
* **Contracts**: Subclasses must implement `run()`, and can optionally override `is_available(sources)` and `extract_params(sources)` [tests/tools/test_registry.py:119-144]().
* **Interoperability**: `RegisteredTool.from_base_tool()` wraps class instances into the exact same runtime structure as decorated functions [tests/tools/test_registry.py:148-158]().

Sources: [core/tool_framework/tool_decorator.py:10-100](), [core/tool/contracts.py:45-115](), [tests/tools/test_registry.py:35-159]()

---

## Tool Surfaces & Availability Contracts

Tools are partitioned into distinct `ToolSurface` categories to restrict execution scopes and prune prompt noise [core/domain/types/tools.py:10-20]().

| Surface | Description |
| :--- | :--- |
| `investigation` | Used by the automated RCA pipeline and data gathering stages [core/domain/types/tools.py:10-20](). |
| `chat` | Available for the LLM during standard conversational agent turns [core/domain/types/tools.py:10-20](). |
| `action` | High-level operations in the interactive shell (e.g., plan updates, approvals) [core/domain/types/tools.py:10-20](). |

### The Availability Contract
Every tool can define an `is_available(sources)` method or callable. This function accepts a dictionary of resolved integration configurations and returns a boolean determining whether the tool is active for the current session [tests/tools/test_registry.py:91-96](). Pruning unavailable tools before every agent turn significantly reduces token consumption and prevents hallucinated tool calls against unconfigured services [tools/registry.py:120-160]().

Sources: [core/domain/types/tools.py:5-20](), [core/tool/contracts.py:60-80](), [tools/registry.py:120-160]()

---

## Declarative Skill Guidance (`SKILL.md`)

OpenSRE attaches declarative markdown guidance files (`SKILL.md`) to registered tools to provide the LLM with expert-level workflows [core/tool_framework/skill_guidance.py:35-45]().

* **Discovery & Loading**: `tools/registry_skill_guidance.py` scans integration directories and package-local skill paths for `SKILL.md` documents [tools/registry_skill_guidance.py:24-52]().
* **Frontmatter Validation**: Each skill defines its target tools via YAML frontmatter, which is validated against known registry tool names [core/tool_framework/skill_guidance.py:180-212](), [tests/core/tool_framework/test_skill_guidance.py:76-114]().
* **Budget Truncation & Injection**: `apply_skill_guidance()` bounds skill content against token budgets, appends success criteria sections, and injects the formatted guidance into the tool's description as an XML `<tool_guidance>` block [tools/registry_skill_guidance.py:80-125](), [core/tool_framework/skill_guidance.py:123-134]().

```mermaid
graph LR
  subgraph "Integrations & Skill Files"
  A["integrations/github/tools/ci_fix/SKILL.md"]
  B["integrations/sentry/tools/skills/.../SKILL.md"]
  end

  subgraph "Skill Framework (tools/registry_skill_guidance.py)"
  C["load_tool_skill_guidance()"]
  D["apply_skill_guidance()"]
  end

  subgraph "Code Entity Space"
  E["RegisteredTool Object Description"]
  end

  A --> C
  B --> C
  C --> D
  D --> E
```
Sources: [core/tool_framework/skill_guidance.py:55-134](), [tools/registry_skill_guidance.py:24-125](), [tests/core/tool_framework/test_skill_guidance.py:17-47]()

---

## Tool Selection Contracts & Failure Telemetry

When tools execute within the ReAct loop or investigation pipelines, errors and exceptions are intercepted, categorized, and reported via structured telemetry.

* **`report_run_error`**: Tool wrappers use `report_run_error` to log failures and dispatch events to Sentry with explicit contextual tags including `surface`, `tool_name`, `source`, and `component` [core/tool/execution.py:67-110](), [tests/tools/test_telemetry.py:32-44]().
* **Severity Classification**: Failures whose cause chains terminate in an unreachable service (such as connection refused, DNS lookup failures, or timeouts) are automatically classified as `warning` severity rather than `error`, suppressing noisy tracebacks for infrastructure outages [core/tool/execution.py:101-110]().

```mermaid
graph TD
  subgraph "Code Entity Space"
  A["BaseTool.run() / @tool Function"] --> B["Client Request Raise Exception"]
  end

  subgraph "Execution & Telemetry (core/tool/execution.py)"
  B --> C["is_service_unreachable(exc)?"]
  C -- "Yes" --> D["report_run_error(severity='warning')"]
  C -- "No" --> E["report_run_error(severity='error')"]
  end

  subgraph "Observability Space"
  D --> F["Sentry SDK / Trace Span"]
  E --> F
  end
```
Sources: [core/tool/execution.py:67-110](), [tests/tools/test_telemetry.py:32-101]()

---

# Page: Interactive Shell Action Tools

# Interactive Shell Action Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/ci-labels-windows.yml](.github/workflows/ci-labels-windows.yml)
- [core/tool/__init__.py](core/tool/__init__.py)
- [core/tool/contracts.py](core/tool/contracts.py)
- [docs/getting-started/interactive-shell-commands.mdx](docs/getting-started/interactive-shell-commands.mdx)
- [docs/guides/headless-cli.mdx](docs/guides/headless-cli.mdx)
- [infrastructure/process/_windows_api.py](infrastructure/process/_windows_api.py)
- [infrastructure/process/windows_job.py](infrastructure/process/windows_job.py)
- [surfaces/interactive_shell/command_registry/integrations.py](surfaces/interactive_shell/command_registry/integrations.py)
- [surfaces/interactive_shell/command_registry/slash_catalog.py](surfaces/interactive_shell/command_registry/slash_catalog.py)
- [surfaces/interactive_shell/command_registry/tools_cmds.py](surfaces/interactive_shell/command_registry/tools_cmds.py)
- [surfaces/interactive_shell/runtime/subprocess_runner/__init__.py](surfaces/interactive_shell/runtime/subprocess_runner/__init__.py)
- [surfaces/interactive_shell/runtime/subprocess_runner/opensre_cli_runner.py](surfaces/interactive_shell/runtime/subprocess_runner/opensre_cli_runner.py)
- [surfaces/interactive_shell/runtime/subprocess_runner/repl_presenter.py](surfaces/interactive_shell/runtime/subprocess_runner/repl_presenter.py)
- [surfaces/interactive_shell/runtime/subprocess_runner/task_streaming.py](surfaces/interactive_shell/runtime/subprocess_runner/task_streaming.py)
- [surfaces/interactive_shell/ui/execution_confirm.py](surfaces/interactive_shell/ui/execution_confirm.py)
- [surfaces/interactive_shell/ui/hooks/confirmation_choice.py](surfaces/interactive_shell/ui/hooks/confirmation_choice.py)
- [surfaces/interactive_shell/ui/tool_browser.py](surfaces/interactive_shell/ui/tool_browser.py)
- [surfaces/shared/terminal/tables/tool_catalog.py](surfaces/shared/terminal/tables/tool_catalog.py)
- [tests/core/agent/orchestration/test_agent_actions.py](tests/core/agent/orchestration/test_agent_actions.py)
- [tests/core/agent/orchestration/test_slash_tool.py](tests/core/agent/orchestration/test_slash_tool.py)
- [tests/infrastructure/process/test_windows_job.py](tests/infrastructure/process/test_windows_job.py)
- [tests/interactive_shell/command_registry/test_integration_browser.py](tests/interactive_shell/command_registry/test_integration_browser.py)
- [tests/interactive_shell/command_registry/test_suggestions.py](tests/interactive_shell/command_registry/test_suggestions.py)
- [tests/interactive_shell/runtime/test_confirm_fallback.py](tests/interactive_shell/runtime/test_confirm_fallback.py)
- [tests/interactive_shell/runtime/test_controller_input_actions.py](tests/interactive_shell/runtime/test_controller_input_actions.py)
- [tests/interactive_shell/runtime/test_repl_presenter.py](tests/interactive_shell/runtime/test_repl_presenter.py)
- [tests/interactive_shell/runtime/test_subprocess_runner.py](tests/interactive_shell/runtime/test_subprocess_runner.py)
- [tests/interactive_shell/shell/test_execution.py](tests/interactive_shell/shell/test_execution.py)
- [tests/interactive_shell/shell/test_execution_windows.py](tests/interactive_shell/shell/test_execution_windows.py)
- [tests/interactive_shell/test_command_registry.py](tests/interactive_shell/test_command_registry.py)
- [tests/interactive_shell/test_commands.py](tests/interactive_shell/test_commands.py)
- [tests/interactive_shell/test_terminal_runtime_turns.py](tests/interactive_shell/test_terminal_runtime_turns.py)
- [tests/interactive_shell/tools/shared/test_execution_policy.py](tests/interactive_shell/tools/shared/test_execution_policy.py)
- [tests/interactive_shell/ui/hooks/test_confirmation_choice.py](tests/interactive_shell/ui/hooks/test_confirmation_choice.py)
- [tests/interactive_shell/ui/test_execution_confirm.py](tests/interactive_shell/ui/test_execution_confirm.py)
- [tests/interactive_shell/ui/test_tool_browser.py](tests/interactive_shell/ui/test_tool_browser.py)
- [tests/tools/interactive_shell/shell/test_risk.py](tests/tools/interactive_shell/shell/test_risk.py)
- [tests/tools/interactive_shell/shell/test_tool_metadata.py](tests/tools/interactive_shell/shell/test_tool_metadata.py)
- [tests/tools/interactive_shell/test_headless_controls.py](tests/tools/interactive_shell/test_headless_controls.py)
- [tests/tools/interactive_shell/test_slash_session_picker.py](tests/tools/interactive_shell/test_slash_session_picker.py)
- [tests/tools/interactive_shell/test_subprocess_primitives.py](tests/tools/interactive_shell/test_subprocess_primitives.py)
- [tests/utils/skill_workflow.py](tests/utils/skill_workflow.py)
- [tools/interactive_shell/actions/cli_command.py](tools/interactive_shell/actions/cli_command.py)
- [tools/interactive_shell/actions/implementation.py](tools/interactive_shell/actions/implementation.py)
- [tools/interactive_shell/actions/llm_provider.py](tools/interactive_shell/actions/llm_provider.py)
- [tools/interactive_shell/actions/shell.py](tools/interactive_shell/actions/shell.py)
- [tools/interactive_shell/actions/slash.py](tools/interactive_shell/actions/slash.py)
- [tools/interactive_shell/actions/task_cancel.py](tools/interactive_shell/actions/task_cancel.py)
- [tools/interactive_shell/cli.py](tools/interactive_shell/cli.py)
- [tools/interactive_shell/shared/slash_catalog.py](tools/interactive_shell/shared/slash_catalog.py)
- [tools/interactive_shell/shell/execution.py](tools/interactive_shell/shell/execution.py)
- [tools/interactive_shell/shell/risk.py](tools/interactive_shell/shell/risk.py)
- [tools/interactive_shell/subprocess.py](tools/interactive_shell/subprocess.py)

</details>



## Purpose and Scope

The `tools/interactive_shell/` package provides the action tool surface that bridges the core OpenSRE agent harness with the interactive terminal environment. It implements primitives for executing local shell commands, dispatching slash commands (`slash_invoke`), managing interactive user choices (`ask_choice`), updating task execution plans (`update_plan`), controlling background tasks (`task_cancel`), running OpenSRE CLI commands (`cli_command`), and switching LLM providers or specialized implementations (`llm_provider`, `implementation`). 

This page details the implementation architecture, execution gates, data flows, and code entities comprising the interactive shell action tool ecosystem.

---

## 1. Shell Execution & Subprocesses (`shell_run`)

The `shell_run` action tool enables the agent to execute local terminal commands [tools/interactive_shell/actions/shell.py:65-128](). It coordinates process lifecycle management, output redirection, and terminal presentation via `execute_shell_tool` [tools/interactive_shell/actions/shell.py:38-55]().

### Implementation & Data Flow

When the agent invokes `shell_run`, the tool harness passes arguments to `execute_shell_tool`, which performs the following operations:
1. Validates that the command string is non-empty [tools/interactive_shell/actions/shell.py:39-41]().
2. Evaluates repository safety guards, such as `git_refusal_during_merge` or `pull_request_checkout_refusal` [tools/interactive_shell/actions/shell.py:43-45]().
3. Invokes `run_shell_command` with a subprocess presenter bound to the active terminal console and an optional thread cancel event [tools/interactive_shell/actions/shell.py:46-51]().
4. Dynamically re-classifies side effects using `shell_command_only_reads` if the command is determined to be read-only (e.g., `git status`, `ls`, `cat`) [tools/interactive_shell/actions/shell.py:52-54]().

```mermaid
graph TD
    A["Agent LLM Action"] --> B["shell_run_tool (RegisteredTool)"]
    B --> C["execute_shell_tool(args, ctx)"]
    C --> D["git_refusal_during_merge(command)"]
    D --> E["run_shell_command(command, presenter, ...)"]
    E --> F["subprocess.Popen (cmd.exe / /bin/sh)"]
    F --> G["shell_command_only_reads(command)"]
    G --> H["Tool Result Payload (dict)"]

    subsource1["tools/interactive_shell/actions/shell.py"]:::source
    subsource2["tools/interactive_shell/shell/runner.py"]:::source
    classDef source fill:none,stroke:none;
```
*Sources: [tools/interactive_shell/actions/shell.py:38-128](), [tools/interactive_shell/shell/runner.py]()*, [tools/interactive_shell/shell/effects.py:1-1](), [tools/interactive_shell/shell/merge_guard.py:1-21]()

### Platform Specifics & Quiet Mode
- **Platform Shells**: Native Windows execution uses `cmd.exe` (requiring caret escaping `^` and `&`/`&&` operators). macOS, Linux, and WSL environments use non-interactive `/bin/sh`. PowerShell commands must be explicitly invoked via `powershell -NoProfile -Command "..."` [tools/interactive_shell/actions/shell.py:68-71]().
- **Quiet Mode**: When `quiet=true`, stdout and stderr are suppressed from printing directly to the interactive shell UI while still returning the full observation payload to the agent [tools/interactive_shell/actions/shell.py:107-116]().

---

## 2. Risk Classification, Execution Gates & Approval

Actions defined within `tools/interactive_shell/` implement strict safety contracts through side-effect categorization and approval flags.

### Side-Effect Levels and Approval

Tools explicitly declare their `SideEffectLevel` and approval requirements when instantiated as `RegisteredTool` instances [tools/interactive_shell/actions/shell.py:122-124](). For instance, `shell_run` requires explicit user approval (`requires_approval=True`) and carries a `SideEffectLevel.MUTATING` classification unless dynamically downgraded to `READ_ONLY` by output inspection [tools/interactive_shell/actions/shell.py:122-124](), [tools/interactive_shell/shell/effects.py:16-16]().

```mermaid
graph TD
    A["RegisteredTool Definition"] --> B{"side_effect_level"}
    B -->|READ_ONLY| C["Automatic Execution / Skip Approval"]
    B -->|MUTATING| D{"requires_approval"}
    D -->|True| E["Prompt User / Check /auto Mode"]
    D -->|False| F["Direct Execution Gate"]

    subsource["tools/interactive_shell/actions/shell.py"]:::source
    classDef source fill:none,stroke:none;
```
*Sources: [tools/interactive_shell/actions/shell.py:65-128](), [core/tool/__init__.py:1-1]()*, [core/tool/contracts.py:1-1]()

---

## 3. Slash Command Action Tool (`slash_invoke`)

The slash command action tool (`slash_invoke`, implemented in [tools/interactive_shell/actions/slash.py]()) allows the agent to execute interactive REPL slash commands programmatically.

### Deferred Interactive Pickers & Exclusive Stdin

Certain slash commands (such as `/integrations remove`, `/integrations setup`, or `/auth login`) invoke interactive pickers powered by `questionary` or `repl_choose_one` [tools/interactive_shell/command_registry/integrations.py:53-115](), [tools/interactive_shell/actions/slash.py:31-41](). If executed inline during an agent turn without exclusive terminal stdin control, these commands would race with the prompt loop and corrupt terminal cursor positioning (`ESC[row;colR`) [tools/interactive_shell/actions/slash.py:31-41]().

To prevent this, `_slash_drives_interactive_picker` evaluates whether a planned command requires exclusive terminal input [tools/interactive_shell/actions/slash.py:57-81]():
- If required and exclusive stdin is not yet active, the command is queued via `session.terminal.pending_prompt_default` with `pending_prompt_autosubmit = True` [tests/core/agent/orchestration/test_slash_tool.py:62-87]().
- If exclusive stdin is active, the command dispatches directly inline [tests/core/agent/orchestration/test_slash_tool.py:140-158]().

```mermaid
graph TD
    A["execute_slash_tool(args, ctx)"] --> B{"_slash_drives_interactive_picker?"}
    B -->|Yes & No Exclusive Stdin| C["Queue as pending_prompt_default (Auto-submit)"]
    B -->|No or Exclusive Stdin Active| D["ctx.slash_ports.dispatch(...)"]
    D --> E["Record History Row (type='slash')"]
    E --> F["_slash_observation() parses outcome"]
    F --> G["Return dict observation to Agent"]

    subsource1["tools/interactive_shell/actions/slash.py"]:::source
    subsource2["surfaces/interactive_shell/command_registry/__init__.py"]:::source
    classDef source fill:none,stroke:none;
```
*Sources: [tools/interactive_shell/actions/slash.py:57-164](), [tests/core/agent/orchestration/test_slash_tool.py:62-158]()*, [surfaces/interactive_shell/command_registry/integrations.py:1-440]()

---

## 4. Workflow, Choice & Control Actions

Aside from shell execution and slash commands, the interactive shell tool tier supplies several workflow management primitives:

| Tool Module / Action | Primary Role | Key Behaviors & Contracts |
| --- | --- | --- |
| `ask_choice` | Interactive User Prompts | Presents option cards or menus to the agent user, returning the selected choice key [tools/interactive_shell/actions/ask_choice.py:1-1]() (inferred). |
| `update_plan` | Task Plan Synchronization | Modifies or updates the structured execution task list tracked in the active session [tools/interactive_shell/actions/update_plan.py:1-1]() (inferred). |
| `task_cancel` | Background Task Termination | Cancels long-running background CLI jobs or recurring loops by task ID [tools/interactive_shell/actions/task_cancel.py:1-1](). |
| `cli_command` | OpenSRE CLI Delegation | Invokes internal OpenSRE CLI subcommands programmatically [tools/interactive_shell/actions/cli_command.py:1-1](). |

*Sources: [tools/interactive_shell/actions/task_cancel.py:1-1](), [tools/interactive_shell/actions/cli_command.py:1-1]()*, [surfaces/interactive_shell/command_registry/tasks_cmds.py:1-1]()

---

## 5. LLM Provider & Implementation Selectors

The tool suite also manages runtime delegation to alternate reasoning engines and coding tool implementations:

- **`llm_provider`**: Implemented in [tools/interactive_shell/actions/llm_provider.py](), allows switching or targeting specific LLM providers and models dynamically during session execution.
- **`implementation`**: Implemented in [tools/interactive_shell/actions/implementation.py](), delegates complex code-generation or repository manipulation tasks to external coding agent drivers such as Claude Code (`run_claude_code_implementation`) [tests/interactive_shell/runtime/test_subprocess_runner.py:142-205]().

```mermaid
graph TD
    A["Agent Turn Planning"] --> B{"Action Tool Selector"}
    B -->|llm_provider| C["tools/interactive_shell/actions/llm_provider.py"]
    B -->|implementation| D["tools/interactive_shell/actions/implementation.py"]
    D --> E["ClaudeCodeAdapter / CLIInvocation"]
    E --> F["Subprocess Execution with Workspace Context"]

    subsource1["tools/interactive_shell/actions/llm_provider.py"]:::source
    subsource2["tools/interactive_shell/actions/implementation.py"]:::source
    subsource3["tools/interactive_shell/implementation/claude_code_executor.py"]:::source
    classDef source fill:none,stroke:none;
```
*Sources: [tools/interactive_shell/actions/llm_provider.py:1-1](), [tools/interactive_shell/actions/implementation.py:1-1](), [tools/interactive_shell/implementation/claude_code_executor.py:1-1]()*

---

## 6. Skill Scripts & Prerequisite Integration

Interactive shell tools interact closely with the OpenSRE skills subsystem via prerequisite gates and setup resumption hooks:

- **Skill Guidance**: Tools receive supplementary instructions and prompt context from active `SKILL.md` definitions.
- **Setup Resumption (`arm_setup_resume`)**: When an agent executing a skill encounters a missing integration prerequisite and invokes `/integrations setup <service>`, `_park_turn_for_setup` records the interrupted turn and queues a resume hook (`arm_setup_resume`) [tools/interactive_shell/actions/slash.py:84-99]() so the skill execution state seamlessly continues once configuration completes [tests/core/agent/orchestration/test_slash_tool.py:98-116]().

*Sources: [tools/interactive_shell/actions/slash.py:84-99](), [tests/core/agent/orchestration/test_slash_tool.py:98-116]()*, [tools/interactive_shell/actions/skill_prerequisite_gate.py:1-1]()

---

# Page: System Tools & Local Agent Fleet

# System Tools & Local Agent Fleet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/runtime_metadata/__init__.py](config/runtime_metadata/__init__.py)
- [config/runtime_metadata/build_info.py](config/runtime_metadata/build_info.py)
- [docs/platform/llm-providers.mdx](docs/platform/llm-providers.mdx)
- [infrastructure/safety/sandbox/runner.py](infrastructure/safety/sandbox/runner.py)
- [infrastructure/scheduling/scheduler/cron_expression.py](infrastructure/scheduling/scheduler/cron_expression.py)
- [integrations/github/tools/ci_analytics/analysis.py](integrations/github/tools/ci_analytics/analysis.py)
- [integrations/github/tools/ci_analytics/collector.py](integrations/github/tools/ci_analytics/collector.py)
- [integrations/github/tools/ci_analytics/loop.py](integrations/github/tools/ci_analytics/loop.py)
- [integrations/github/tools/ci_analytics/metrics.py](integrations/github/tools/ci_analytics/metrics.py)
- [integrations/github/tools/ci_analytics/models.py](integrations/github/tools/ci_analytics/models.py)
- [integrations/github/tools/ci_analytics/render.py](integrations/github/tools/ci_analytics/render.py)
- [integrations/github/tools/ci_analytics/tool.py](integrations/github/tools/ci_analytics/tool.py)
- [integrations/llm_cli/__init__.py](integrations/llm_cli/__init__.py)
- [surfaces/cli/commands/work.py](surfaces/cli/commands/work.py)
- [surfaces/shared/llm_setup/catalog.py](surfaces/shared/llm_setup/catalog.py)
- [tests/cli/test_model_persistence_scenarios.py](tests/cli/test_model_persistence_scenarios.py)
- [tests/cli/test_work_command.py](tests/cli/test_work_command.py)
- [tests/cli/wizard/test_model_selection.py](tests/cli/wizard/test_model_selection.py)
- [tests/config/test_runtime_metadata.py](tests/config/test_runtime_metadata.py)
- [tests/config/test_runtime_metadata_perf.py](tests/config/test_runtime_metadata_perf.py)
- [tests/fleet_monitoring/test_lifecycle.py](tests/fleet_monitoring/test_lifecycle.py)
- [tests/fleet_monitoring/test_pricing.py](tests/fleet_monitoring/test_pricing.py)
- [tests/fleet_monitoring/test_probe.py](tests/fleet_monitoring/test_probe.py)
- [tests/fleet_monitoring/test_tail.py](tests/fleet_monitoring/test_tail.py)
- [tests/integrations/github/test_ci_analytics_snapshots.py](tests/integrations/github/test_ci_analytics_snapshots.py)
- [tests/sandbox/test_runner.py](tests/sandbox/test_runner.py)
- [tests/scheduler/test_cron_expression.py](tests/scheduler/test_cron_expression.py)
- [tests/shared/llm_setup/test_catalog.py](tests/shared/llm_setup/test_catalog.py)
- [tests/tools/test_ci_reliability_loop.py](tests/tools/test_ci_reliability_loop.py)
- [tests/tools/test_github_ci_analytics.py](tests/tools/test_github_ci_analytics.py)
- [tests/tools/test_python_execution_runtime_inputs.py](tests/tools/test_python_execution_runtime_inputs.py)
- [tests/tools/test_python_execution_tool.py](tests/tools/test_python_execution_tool.py)
- [tests/tools/test_scheduled_loops.py](tests/tools/test_scheduled_loops.py)
- [tests/tools/test_work_items_tools.py](tests/tools/test_work_items_tools.py)
- [tests/utils/polling.py](tests/utils/polling.py)
- [tests/utils/test_polling.py](tests/utils/test_polling.py)
- [tools/interactive_shell/implementation/claude_code_executor.py](tools/interactive_shell/implementation/claude_code_executor.py)
- [tools/system/fleet_monitoring/pricing.py](tools/system/fleet_monitoring/pricing.py)
- [tools/system/fleet_monitoring/probe.py](tools/system/fleet_monitoring/probe.py)
- [tools/system/python_execution_tool/__init__.py](tools/system/python_execution_tool/__init__.py)
- [tools/system/scheduled_loops/tool.py](tools/system/scheduled_loops/tool.py)
- [tools/system/work_items/tool.py](tools/system/work_items/tool.py)

</details>



This page covers the implementation of `tools/system/`, which houses foundational utilities for sandboxed code execution, local AI agent fleet monitoring, durable work items, scheduled loops, and repository/CI analytics. These tools bridge local developer operations with OpenSRE's automated execution and management harness.

---

## Local AI Agent Fleet & Monitoring

The local agent fleet subsystem (`fleet_monitoring`) provides a unified observability and coordination layer for AI coding agents running on local workstations, such as Claude Code, Cursor, Aider, and Codex. It applies SRE principles—golden signals, cost tracking, and lifecycle management—to local AI developer environments.

### Architecture & Discovery
The fleet management system uses OS process scanning to discover active agent instances, pairing them with token meters and pricing models.

```mermaid
graph TD
    subgraph "Local Fleet Management Subsystem"
        A["/agents Dashboard"] -- "queries" --> B["AgentRegistry"]
        B -- "persists to" --> C["agents.jsonl"]
        D["discover_agents()"] -- "scans OS" --> E["Process Table"]
        D -- "populates" --> B
        F["Sampler Tick"] -- "probes" --> G["psutil"]
        F -- "updates" --> H["ClaudeCodeMeter"]
        I["Bus Broker"] -- "Pub/Sub" --> J["BusMessage"]
    end

    subgraph "Code Entity Space"
        B["AgentRegistry [tools/system/fleet_monitoring/registry.py]"]
        D["discover_agents() [tools/system/fleet_monitoring/discovery.py]"]
        F["sampler.py [tools/system/fleet_monitoring/sampler.py]"]
        H["ClaudeCodeMeter [tools/system/fleet_monitoring/meters.py]"]
        G["probe() [tools/system/fleet_monitoring/probe.py]"]
        J["BusMessage [tools/system/fleet_monitoring/bus.py]"]
    end
```
Sources: [tools/system/fleet_monitoring/probe.py:1-12](), [tools/system/fleet_monitoring/pricing.py:48-48](), [tools/system/fleet_monitoring/meters.py:1-10]()

### Token Metering & Cost Projection
OpenSRE implements per-provider meters to calculate real-time throughput and burn rates by tailing agent log files. Pricing is resolved offline using LiteLLM snapshots to avoid process-wide import nondeterminism.

| Component | Responsibility | Code Reference |
| :--- | :--- | :--- |
| `ClaudeCodeMeter` | Parses `session.jsonl` to extract `TokenUsage` (input, output, cache buckets). | `tools/system/fleet_monitoring/meters.py` |
| `ModelPrice` | Holds USD rates for input, output, and cache-read/creation tokens. | [tools/system/fleet_monitoring/pricing.py:69-75]() |
| Local Snapshot | Sourced from `model_prices_and_context_window_backup.json` for offline pricing. | [tools/system/fleet_monitoring/pricing.py:8-19]() |
| `$/hr` Calculation | Projected hourly burn rate derived from a trailing 60s usage window. | [tools/system/fleet_monitoring/pricing.py:1-6]() |

```mermaid
sequenceDiagram
    participant P as "AgentProcess"
    participant L as "SessionJSONL"
    participant M as "ClaudeCodeMeter"
    participant PR as "ModelPrice"
    participant D as "Dashboard"

    P->>L: "Writes token usage"
    M->>L: "Tail/Poll log file"
    M->>M: "Calculate TokenUsage"
    D->>M: "Get recent usage window"
    D->>PR: "usd_per_hour_for_usage()"
    PR->>PR: "Apply LiteLLM Rates"
    PR-->>D: "Return $/hr string"
```
Sources: [tools/system/fleet_monitoring/pricing.py:1-25](), [tools/system/fleet_monitoring/pricing.py:69-100]()

Sources: [tools/system/fleet_monitoring/probe.py:1-191](), [tools/system/fleet_monitoring/pricing.py:1-161]()

---

## Sandboxed Python Execution

The `execute_python_code` tool enables the agent to run model-generated Python scripts inside a restricted subprocess runner.

### Implementation Details
*   **Class Definition**: Defined via `PythonExecutionTool` extending `BaseTool` [tools/system/python_execution_tool/__init__.py:30-33]().
*   **Safety & Isolation**: Requires explicit user approval (`requires_approval = True`) [tools/system/python_execution_tool/__init__.py:38](). Network access is blocked by default and only enabled when `allow_network=True` is passed for approved API analysis [tools/system/python_execution_tool/__init__.py:45-48]().
*   **Runtime Context Injection**: Automatically injects `opensre_runtime` facts (version, PID, host, cloud, disk, memory, tools) into the script's `inputs` global dictionary [tools/system/python_execution_tool/__init__.py:80-88]().
*   **Credential Hydration**: Securely extracts approved integration credentials (e.g., `github_token`) through `execution_env` and `github_extract_params` [tools/system/python_execution_tool/__init__.py:17]().

Sources: [tools/system/python_execution_tool/__init__.py:1-145]()

---

## Durable Work Items & Reminders

The work items subsystem provides human-in-the-loop task tracking, todos, and reminder scheduling directly inside agent turns.

### Tool Actions & Validation
*   **`work_task_add`**: Creates durable work items with metadata like priority (`WORK_ITEM_PRIORITIES`), project classification, and due dates [tools/system/work_items/tool.py:64-136]().
*   **Reminder Integration**: Supports one-shot reminder scheduling via `schedule_item_reminder`, dispatching notifications to Slack, Telegram, Discord, or Rocket.Chat [tools/system/work_items/reminders.py](), [tools/system/work_items/tool.py:34-37]().
*   **Validation Rules**: Enforces strict input validation on datetimes (`validate_datetime_arg`) and delivery targets (`delivery_targets`) [tools/system/work_items/validation.py](), [tools/system/work_items/tool.py:156-171]().

Sources: [tools/system/work_items/tool.py:1-179](), [tools/system/work_items/validation.py]()

---

## Scheduled Loops & Background Tasks

The scheduled loops subsystem allows agents and operators to manage recurring automated tasks stored in the local scheduler task store.

### Key Capabilities
*   **`list_scheduled_loops`**: Summarizes active and paused cron-driven tasks, rendering human-readable cadences (e.g., "weekdays at 08:00") and tracking execution health [tools/system/scheduled_loops/tool.py:21-155]().
*   **Cron Parsing**: Utilizes `build_cron_trigger` to parse both standard 5-field crontab expressions and 6-field expressions with leading seconds for high-frequency polling [infrastructure/scheduling/scheduler/cron_expression.py:1-127]().
*   **Organization Scoping**: Ensures background tasks respect caller organization boundaries (`_visible_to_this_turn`) [tools/system/scheduled_loops/tool.py:41-53]().

Sources: [tools/system/scheduled_loops/tool.py:1-261](), [infrastructure/scheduling/scheduler/cron_expression.py:1-190]()

---

## CI Reliability & Local Repo Insights

OpenSRE provides deep repository introspection tools, notably `analyze_github_ci_reliability` under `integrations/github/tools/ci_analytics/` [integrations/github/tools/ci_analytics/tool.py:1-67]().

### Analytics Pipeline
*   **Data Collection**: Fetches workflow runs and pull request histories via GitHub REST APIs [integrations/github/tools/ci_analytics/collector.py:1-21]().
*   **Failure Classification**: Differentiates between CI infrastructure faults (`FailureKind.RELIABILITY`), source code errors (`FailureKind.SOURCE`), and unresolved failures (`FailureKind.UNRESOLVED`) [integrations/github/tools/ci_analytics/metrics.py:23-29](), [tests/tools/test_github_ci_analytics.py:100-123]().
*   **Background Prefetching**: Supports asynchronous pre-fetching (`prefetch_ci_analysis`) to minimize latency during agent interactions [integrations/github/tools/ci_analytics/tool.py:95-123]().
*   **Recurring Reliability Loops**: Integrates with the scheduler via `loop.py` to automate daily or weekly CI health digests delivered directly to developer shells [integrations/github/tools/ci_analytics/loop.py:1-144](), [tests/tools/test_ci_reliability_loop.py:26-43]().

Sources: [integrations/github/tools/ci_analytics/tool.py:1-187](), [integrations/github/tools/ci_analytics/loop.py:1-184](), [tests/tools/test_github_ci_analytics.py:1-194]()

---

# Page: Observability & Cloud Tools

# Observability & Cloud Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/opensearch.py](config/constants/opensearch.py)
- [core/domain/types/evidence.py](core/domain/types/evidence.py)
- [docs/integrations/databases/opensearch.mdx](docs/integrations/databases/opensearch.mdx)
- [integrations/elasticsearch/client.py](integrations/elasticsearch/client.py)
- [integrations/elasticsearch/search_failures.py](integrations/elasticsearch/search_failures.py)
- [integrations/elasticsearch/tools/__init__.py](integrations/elasticsearch/tools/__init__.py)
- [integrations/grafana/base.py](integrations/grafana/base.py)
- [integrations/grafana/loki.py](integrations/grafana/loki.py)
- [integrations/grafana/mimir.py](integrations/grafana/mimir.py)
- [integrations/grafana/tempo.py](integrations/grafana/tempo.py)
- [integrations/grafana/tools/__init__.py](integrations/grafana/tools/__init__.py)
- [integrations/jenkins/__init__.py](integrations/jenkins/__init__.py)
- [integrations/openobserve/tools/openobserve_logs_tool/__init__.py](integrations/openobserve/tools/openobserve_logs_tool/__init__.py)
- [integrations/opensearch/tools/opensearch_analytics_tool/__init__.py](integrations/opensearch/tools/opensearch_analytics_tool/__init__.py)
- [integrations/sentry/__init__.py](integrations/sentry/__init__.py)
- [integrations/sentry/client.py](integrations/sentry/client.py)
- [integrations/sentry/tools/sentry_uptime_digest_tool/__init__.py](integrations/sentry/tools/sentry_uptime_digest_tool/__init__.py)
- [integrations/sentry/uptime.py](integrations/sentry/uptime.py)
- [integrations/tempo/__init__.py](integrations/tempo/__init__.py)
- [tests/e2e/tempo/__init__.py](tests/e2e/tempo/__init__.py)
- [tests/e2e/tempo/local_seed.py](tests/e2e/tempo/local_seed.py)
- [tests/e2e/tempo/tempo-local.yaml](tests/e2e/tempo/tempo-local.yaml)
- [tests/e2e/tempo/test_local_seed.py](tests/e2e/tempo/test_local_seed.py)
- [tests/integrations/elasticsearch/test_client.py](tests/integrations/elasticsearch/test_client.py)
- [tests/integrations/grafana/test_loki.py](tests/integrations/grafana/test_loki.py)
- [tests/integrations/grafana/test_mimir.py](tests/integrations/grafana/test_mimir.py)
- [tests/integrations/grafana/test_seed_calls.py](tests/integrations/grafana/test_seed_calls.py)
- [tests/integrations/grafana/test_tempo.py](tests/integrations/grafana/test_tempo.py)
- [tests/integrations/sentry/test_morning_digest_runner.py](tests/integrations/sentry/test_morning_digest_runner.py)
- [tests/integrations/sentry/test_uptime.py](tests/integrations/sentry/test_uptime.py)
- [tests/integrations/sentry/test_uptime_digest_tool.py](tests/integrations/sentry/test_uptime_digest_tool.py)
- [tests/integrations/test_tempo.py](tests/integrations/test_tempo.py)
- [tests/tools/conftest.py](tests/tools/conftest.py)
- [tests/tools/test_elasticsearch_logs_tool.py](tests/tools/test_elasticsearch_logs_tool.py)
- [tests/tools/test_grafana_alert_rules_tool.py](tests/tools/test_grafana_alert_rules_tool.py)
- [tests/tools/test_grafana_logs_tool.py](tests/tools/test_grafana_logs_tool.py)
- [tests/tools/test_grafana_metrics_tool.py](tests/tools/test_grafana_metrics_tool.py)
- [tests/tools/test_grafana_service_names_tool.py](tests/tools/test_grafana_service_names_tool.py)
- [tests/tools/test_grafana_traces_tool.py](tests/tools/test_grafana_traces_tool.py)
- [tests/tools/test_integration_wave_tools.py](tests/tools/test_integration_wave_tools.py)
- [tests/tools/test_openobserve_logs_tool.py](tests/tools/test_openobserve_logs_tool.py)
- [tests/tools/test_opensearch_analytics_tool.py](tests/tools/test_opensearch_analytics_tool.py)
- [tests/tools/test_snowflake_query_history_tool.py](tests/tools/test_snowflake_query_history_tool.py)
- [tests/tools/utils/test_metric_summary.py](tests/tools/utils/test_metric_summary.py)

</details>



OpenSRE provides a robust suite of over 90 investigation and automation tools, focusing deeply on cloud provider services (especially AWS) and observability platforms such as Grafana (Loki, Mimir, Tempo, alerts), Datadog, CloudWatch, Honeycomb, Coralogix, Elasticsearch, OpenSearch, OpenObserve, SigNoz, VictoriaLogs, Splunk, New Relic, Groundcover, and Sentry. These tools handle high-volume telemetry by applying structured evidence mapping and bounded retrieval to ensure critical diagnostic data stays within LLM context limits.

---

## Architecture & Data Flow

Observability tools in OpenSRE follow a standardized lifecycle: they are auto-registered via the tool registry (`tools/registry_discovery.py`), dynamically resolve credentials from configuration models at runtime, and employ `evidence_mapper` functions to reduce raw API responses into concise, AI-consumable summaries.

### Telemetry Evidence Mapping

OpenSRE uses an `evidence_mapper` pattern to transform raw tool outputs into structured evidence entries.

- **Source Attribution**: Every tool execution that finds data calls `record_evidence_entry` to link the finding back to the specific tool and integration source [core/domain/types/evidence.py:25-48]().
- **Bounded Retrieval**: Tools enforce strict hard limits (e.g., `_MAX_HARD_LIMIT = 200` or stream caps) to prevent context overflow [integrations/opensearch/tools/opensearch_analytics_tool/__init__.py:14-21]().
- **Normalization**: Clients handle metric temporality, pagination clamping, and timestamp coercion to ensure uniform data shapes regardless of the backend API [integrations/grafana/loki.py:59-94]().

### Tool Data Flow Diagram

```mermaid
graph TD
    subgraph "External_Platforms"
        RAW["Raw_Telemetry_APIs"]
    end

    subgraph "Integration_Layer"
        CONFIG["StrictConfigModel"]
        CLIENT["Integration_Client"]
    end

    subgraph "Tool_System"
        TOOL["BaseTool.run()"]
        MAPPER["evidence_mapper()"]
    end

    subgraph "Agent_Context"
        EVIDENCE["record_evidence_entry()"]
        OBSERVATION["Tool_Output_JSON"]
    end

    RAW --> CLIENT
    CONFIG --> CLIENT
    CLIENT --> TOOL
    TOOL --> MAPPER
    MAPPER --> EVIDENCE
    TOOL --> OBSERVATION
```

Sources: [core/domain/types/evidence.py:25-48](), [integrations/opensearch/tools/opensearch_analytics_tool/__init__.py:14-21](), [integrations/grafana/loki.py:59-94]()

---

## Grafana & Open-Source Observability Ecosystem

OpenSRE supports deep integration with Grafana (Loki, Mimir, Tempo, alerts) and SigNoz for unified open-source observability.

### Grafana Stack
The Grafana integration suite manages authentication via Service Account Tokens (Bearer) and Basic Auth across Grafana Cloud and self-hosted instances [integrations/grafana/tools/__init__.py:11-31]().

- **Loki (Logs)**: The `LokiMixin` flattens log streams and values into a standard `timestamp`/`message`/`labels` structure [integrations/grafana/loki.py:79-94](). It enforces safety caps such as `_MAX_LOKI_LOG_LINES` [integrations/grafana/loki.py:12]().
- **Tempo (Traces)**: Queries distributed tracing backends for span correlation [integrations/grafana/tempo.py:1-20]().
- **Mimir (Metrics)**: Handles Prometheus-compatible metric queries [integrations/grafana/mimir.py:1-10]().
- **Alert Rules**: `query_grafana_alert_rules` fetches active notification states and evaluation health [integrations/grafana/tools/grafana_alert_rules_tool.py:1-20]().

### SigNoz
The `SigNozClient` uses the Query Range API (`/api/v5/query_range`) to fetch unified logs, metrics, and traces [integrations/signoz/client.py:1-30](). It maps infrastructure signals (such as `system_cpu_usage`) and calculates error rates over spans.

Sources: [integrations/grafana/loki.py:12-94](), [integrations/grafana/tools/__init__.py:11-31](), [integrations/signoz/client.py:1-30]()

---

## Log Analytics, Search & Error Tracking

### Elasticsearch, OpenSearch & OpenObserve
- **OpenObserve**: The `query_openobserve_logs` tool supports Bearer token and Basic auth, performing SQL-based log searches across specific streams [tests/tools/test_openobserve_logs_tool.py:37-58]().
- **OpenSearch / Elasticsearch**: The `ElasticsearchClient` interacts directly with REST APIs via `httpx` (avoiding heavy SDK dependencies) supporting No Auth, API Key (`ApiKey <key>`), and HTTP Basic auth [integrations/elasticsearch/client.py:1-17](). The `ElasticsearchLogsTool` and `OpenSearchAnalyticsTool` wrap this client to search logs with bounded limits [integrations/elasticsearch/tools/__init__.py:48-92](), [integrations/opensearch/tools/opensearch_analytics_tool/__init__.py:72-98]().

### Error Tracking (Sentry)
OpenSRE queries Sentry for recent issues, project metrics, and stack traces via `SentryConfig` and associated API clients [integrations/sentry/__init__.py:58-85](). It supports an "Uptime Watch" feature that polls Sentry uptime monitors and triggers alerts across messaging transports [integrations/sentry/uptime.py:1-30]().

Sources: [tests/tools/test_openobserve_logs_tool.py:37-58](), [integrations/elasticsearch/client.py:1-17](), [integrations/elasticsearch/tools/__init__.py:48-92](), [integrations/opensearch/tools/opensearch_analytics_tool/__init__.py:72-98](), [integrations/sentry/__init__.py:58-85]()

---

## Cloud Platforms & AWS Tool Suites

OpenSRE integrates with AWS infrastructure using `boto3`, supporting IAM Role Assumption and static credentials for investigation and remediation tasks.

- **EKS**: Tools for listing clusters, namespaces, deployments, pods, and logs.
- **Lambda**: Retrieves function configurations, invocation metrics, and error logs.
- **S3 & EC2 / ELB**: Inspects bucket objects, instance health metrics, and load balancer target states.
- **CloudTrail & SQS**: Audits account security events and inspects queue depth and message attributes.
- **RDS**: Queries database instance performance metrics and parameter groups.

Sources: [tests/tools/conftest.py:21-62]()

---

## Observability & Cloud Tools to Code Mapping (Part 1)

This diagram associates observability and log search integrations with their specific implementation classes and modules in the codebase.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        GrafanaLogs["Grafana Loki Logs"]
        OpenSearch["OpenSearch Analytics"]
        ElasticLogs["Elasticsearch Logs"]
        OpenObserve["OpenObserve Logs"]
        SentryIssues["Sentry Error Tracking"]
    end

    subgraph "Code_Entity_Space"
        LokiMixin["integrations.grafana.loki.LokiMixin"]
        OSAnalytics["integrations.opensearch.tools.opensearch_analytics_tool.query_opensearch_analytics"]
        ESTool["integrations.elasticsearch.tools.ElasticsearchLogsTool"]
        OO_Tool["integrations.openobserve.tools.openobserve_logs_tool.query_openobserve_logs"]
        SentryConfig["integrations.sentry.SentryConfig"]
    end

    GrafanaLogs --> LokiMixin
    OpenSearch --> OSAnalytics
    ElasticLogs --> ESTool
    OpenObserve --> OO_Tool
    SentryIssues --> SentryConfig
```

Sources: [integrations/grafana/loki.py:27](), [integrations/opensearch/tools/opensearch_analytics_tool/__init__.py:72](), [integrations/elasticsearch/tools/__init__.py:48](), [tests/tools/test_openobserve_logs_tool.py:28](), [integrations/sentry/__init__.py:58]()

---

## Observability & Cloud Tools to Code Mapping (Part 2)

This diagram bridges cloud providers, APM platforms, and metrics backends to their respective client and tool modules.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        SigNozPlatform["SigNoz APM & Metrics"]
        HoneycombTraces["Honeycomb Traces"]
        AWSCloud["AWS EKS / Lambda / S3"]
        GrafanaMetrics["Grafana Mimir Metrics"]
    end

    subgraph "Code_Entity_Space"
        SigNozClient["integrations.signoz.client.SigNozClient"]
        HoneycombTool["integrations.honeycomb.tools.HoneycombTracesTool"]
        AWSFixtures["tests.tools.conftest.mock_boto3_client"]
        MimirMixin["integrations.grafana.mimir.MimirMixin"]
    end

    SigNozPlatform --> SigNozClient
    HoneycombTraces --> HoneycombTool
    AWSCloud --> AWSFixtures
    GrafanaMetrics --> MimirMixin
```

Sources: [integrations/signoz/client.py:1](), [tests/tools/conftest.py:21](), [integrations/grafana/mimir.py:1]()

---

# Page: Database, Workflow & Incident Tools

# Database, Workflow & Incident Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/gitlab.py](config/constants/gitlab.py)
- [config/constants/groundcover.py](config/constants/groundcover.py)
- [config/constants/vercel.py](config/constants/vercel.py)
- [integrations/config_models.py](integrations/config_models.py)
- [integrations/coralogix/client.py](integrations/coralogix/client.py)
- [integrations/google_docs/tools/__init__.py](integrations/google_docs/tools/__init__.py)
- [integrations/groundcover/__init__.py](integrations/groundcover/__init__.py)
- [integrations/groundcover/config.py](integrations/groundcover/config.py)
- [integrations/groundcover/setup.py](integrations/groundcover/setup.py)
- [integrations/honeycomb/client.py](integrations/honeycomb/client.py)
- [integrations/honeycomb/config.py](integrations/honeycomb/config.py)
- [integrations/honeycomb/setup.py](integrations/honeycomb/setup.py)
- [integrations/honeycomb/tools/__init__.py](integrations/honeycomb/tools/__init__.py)
- [integrations/honeycomb/verifier.py](integrations/honeycomb/verifier.py)
- [integrations/opsgenie/tools/__init__.py](integrations/opsgenie/tools/__init__.py)
- [integrations/trello/__init__.py](integrations/trello/__init__.py)
- [integrations/trello/client.py](integrations/trello/client.py)
- [integrations/trello/config.py](integrations/trello/config.py)
- [integrations/trello/verifier.py](integrations/trello/verifier.py)
- [integrations/vercel/client.py](integrations/vercel/client.py)
- [integrations/vercel/tools/__init__.py](integrations/vercel/tools/__init__.py)
- [integrations/vercel/tools/_evidence.py](integrations/vercel/tools/_evidence.py)
- [integrations/yandex_cloud/availability.py](integrations/yandex_cloud/availability.py)
- [integrations/yandex_cloud/logging_client.py](integrations/yandex_cloud/logging_client.py)
- [integrations/yandex_cloud/monitoring_client.py](integrations/yandex_cloud/monitoring_client.py)
- [integrations/yandex_cloud/rest_client.py](integrations/yandex_cloud/rest_client.py)
- [surfaces/cli/wizard/components.py](surfaces/cli/wizard/components.py)
- [surfaces/cli/wizard/probes.py](surfaces/cli/wizard/probes.py)
- [tests/cli/test_prompt_support.py](tests/cli/test_prompt_support.py)
- [tests/cli/wizard/test_prompts.py](tests/cli/wizard/test_prompts.py)
- [tests/e2e/trello/__init__.py](tests/e2e/trello/__init__.py)
- [tests/e2e/trello/test_orchestrator.py](tests/e2e/trello/test_orchestrator.py)
- [tests/filestorage/test_bucket_exposure.py](tests/filestorage/test_bucket_exposure.py)
- [tests/integrations/honeycomb/test_client.py](tests/integrations/honeycomb/test_client.py)
- [tests/integrations/test_config_validation.py](tests/integrations/test_config_validation.py)
- [tests/integrations/test_groundcover_integration.py](tests/integrations/test_groundcover_integration.py)
- [tests/integrations/test_store.py](tests/integrations/test_store.py)
- [tests/integrations/test_trello.py](tests/integrations/test_trello.py)
- [tests/integrations/test_validator_sentry_capture.py](tests/integrations/test_validator_sentry_capture.py)
- [tests/integrations/vercel/test_client.py](tests/integrations/vercel/test_client.py)
- [tests/tools/test_honeycomb_traces_tool.py](tests/tools/test_honeycomb_traces_tool.py)
- [tests/tools/test_opsgenie_alert_detail_tool.py](tests/tools/test_opsgenie_alert_detail_tool.py)
- [tests/tools/test_opsgenie_alerts_tool.py](tests/tools/test_opsgenie_alerts_tool.py)
- [tests/tools/test_vercel_deployment_status_tool.py](tests/tools/test_vercel_deployment_status_tool.py)
- [tests/tools/test_vercel_logs_tool.py](tests/tools/test_vercel_logs_tool.py)

</details>



OpenSRE provides a comprehensive suite of tool integrations and client wrappers for inspecting database health, executing workflow orchestration queries, and managing incident platforms. These tools supply read-only access to diagnostic views, profiler data, active query lists, worker statuses, and orchestration states, enabling deep root cause analysis (RCA) and automated operational workflows across distributed environments.

---

## Database & Streaming Tools

OpenSRE integrates with relational, NoSQL, analytical, and streaming databases to detect throttling, connection contention, and resource pressure.

### Relational Databases (PostgreSQL, MySQL, MariaDB, Azure SQL, Supabase)

Relational database tools inherit from base configuration patterns like `RelationalConfigBase` [integrations/_relational.py:43-72]() and utilize standardized connection resolution helpers to ensure credentials never appear in LLM tool signatures [integrations/postgresql/__init__.py:104-130]().

- **PostgreSQL**:
    - **Config**: `PostgreSQLConfig` normalizes host, port (default 5432), and `ssl_mode` (default `"prefer"`) [integrations/postgresql/__init__.py:43-72]().
    - **Validation**: `validate_postgresql_config` executes `SELECT version()` to verify connectivity [integrations/postgresql/__init__.py:155-187]().
    - **Tools**: Includes `get_postgresql_current_queries` and `get_postgresql_slow_queries` (ranking by elapsed time from `pg_stat_statements`).
- **MySQL & MariaDB**:
    - `get_mysql_current_processes` and `get_mariadb_process_list` retrieve active server processes, filtering out idle or sleeping connections to highlight locking bottlenecks.
- **Azure SQL & Supabase**:
    - Integrates via Dynamic Management Views (DMVs) or PostgREST endpoints to detect resource governance throttling, slow queries, and active connection counts.

Sources: `[integrations/_relational.py:43-72]`, `[integrations/postgresql/__init__.py:43-187]()`

### NoSQL & Analytical (MongoDB/Atlas, ClickHouse, Snowflake, Redis)

- **MongoDB / Atlas**:
    - **Config**: Supports `MONGODB_CONNECTION_STRING` (including `+srv` for Atlas) and TLS configuration [docs/mongodb.mdx:31-43]().
    - **Diagnostic Tools**:
        - `get_mongodb_server_status`: Uptime, connections, and memory metrics [docs/mongodb.mdx:98]().
        - `get_mongodb_current_ops`: Active operations exceeding execution thresholds [docs/mongodb.mdx:99]().
        - `get_mongodb_profiler_data`: Slow queries extracted from `system.profile` [docs/mongodb.mdx:101]().
        - `get_mongodb_replica_status`: Member health and heartbeat lag [docs/mongodb.mdx:100]().
- **ClickHouse**: Provides `ClickHouseQueryActivityTool` for real-time query performance monitoring and `ClickHouseSystemHealthTool` for cluster-level resource metrics.
- **Snowflake & Redis**: Inspects warehouse load, query history, memory usage, and key hit ratios via authenticated client wrappers.

Sources: `[docs/mongodb.mdx:31-106]()`

### Streaming & Messaging (Kafka, RabbitMQ)

- **Kafka**:
    - **Config**: `KafkaConfig` manages `bootstrap_servers` and SASL authentication mechanisms [integrations/kafka/__init__.py:35-61]().
    - **Validation**: Uses `AdminClient.list_topics` to verify cluster reachability [integrations/kafka/__init__.py:158-183]().
    - **Health Monitoring**: `get_topic_health` retrieves partition offsets, replicas, and In-Sync Replica (ISR) status [integrations/kafka/__init__.py:185-210]().
- **RabbitMQ**:
    - **Mechanism**: Communicates via the HTTP Management API (default port 15672) rather than raw AMQP to access rich JSON descriptions of queues, exchanges, and alarms [integrations/rabbitmq/__init__.py:6-16]().
    - **Config**: `RabbitMQConfig` handles vhost-scoped paths and authentication [integrations/rabbitmq/__init__.py:52-101]().
    - **Validation**: Calls `/api/overview` to verify management plugin availability [integrations/rabbitmq/__init__.py:186-210]().

Sources: `[integrations/kafka/__init__.py:35-210]`, `[integrations/rabbitmq/__init__.py:6-210]()`

**Entity Mapping: Database Query Execution**
```mermaid
graph LR
    subgraph "Natural Language Space"
        User["'Find slow queries in PostgreSQL'"]
    end
    
    subgraph "Code Entity Space"
        Agent["core.agent_harness.run_turn"]
        Tool["get_postgresql_slow_queries"]
        Config["PostgreSQLConfig"]
        Client["integrations/postgresql.py"]
        DB["PostgreSQL DB"]
        
        Agent -->|Invokes| Tool
        Tool -->|Resolves| Config
        Tool -->|Queries| Client
        Client -->|SQL SELECT| DB
    end

    User -.-> Agent
```
*Sources: [integrations/postgresql/__init__.py:43-187]()*

---

## Workflow & Orchestration Platforms

OpenSRE integrates with modern workflow schedulers and deployment platforms to inspect pipeline runs, worker health, and release lifecycles.

### Workflow & Task Engines (Prefect, Airflow, Dagster, Temporal, Jenkins)

- **Prefect**:
    - **`PrefectWorkerHealthTool`**: Monitors work pools and workers, identifying `NOT_READY` or paused pools and reporting unhealthy worker heartbeats [tests/tools/test_prefect_worker_health_tool.py:84-109]().
    - **Evidence Mapping**: `_map_prefect_worker_health` records pool and worker metrics into the active investigation session [tests/tools/test_prefect_worker_health_tool.py:188-210]().
- **Airflow, Dagster & Temporal**:
    - Provides integration clients and tools under `integrations/airflow/`, `integrations/dagster/`, and `integrations/temporal/` to query DAG failures, task execution timelines, and workflow run states.
- **Jenkins**:
    - Inspects build execution status, console logs, and pipeline failure causes via REST API clients.

Sources: `[tests/tools/test_prefect_worker_health_tool.py:10-210]()`

### Deployment & Cloud Infrastructure (ArgoCD, Helm, Vercel, Railway, Yandex Cloud)

- **ArgoCD & Helm**: Subprocess wrappers and client integrations for inspecting application synchronization states, cluster health, release revisions, and rendered manifests.
- **Vercel**:
    - **Client**: `VercelClient` wraps REST endpoints for deployment status, project metadata, and runtime log retrieval [integrations/vercel/client.py:1-35]().
    - **Constants**: Configures `VERCEL_API_BASE_URL` (`https://api.vercel.com`) and log read timeouts [config/constants/vercel.py:1-23]().
- **Railway & Yandex Cloud**:
    - **Yandex Cloud**: `YandexCloudRestClient` provides read-only REST access across Yandex Cloud services using uniform pagination and endpoint resolution [integrations/yandex_cloud/rest_client.py:1-45]().

Sources: `[integrations/vercel/client.py:1-35]`, `[config/constants/vercel.py:1-24]`, `[integrations/yandex_cloud/rest_client.py:1-45]()`

**Entity Mapping: Workflow Health Inspection**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Alert["Alert: 'Prefect Work Pool batch is unhealthy'"]
    end

    subgraph "Code Entity Space"
        Stage["gather_evidence_loop"]
        HealthTool["PrefectWorkerHealthTool"]
        Client["make_prefect_client"]
        Mapper["_map_prefect_worker_health"]
        Evidence["SessionCore.evidence"]
        
        Stage -->|Runs| HealthTool
        HealthTool -->|API Request| Client
        HealthTool -->|JSON Payload| Mapper
        Mapper -->|Records| Evidence
    end

    Alert -.-> Stage
```
*Sources: [tests/tools/test_prefect_worker_health_tool.py:10-164](), [integrations/prefect/tools/__init__.py]()*

---

## Incident Management & Productivity Platforms

OpenSRE integrates with notification, paging, and ticketing platforms to synchronize incident metadata and track remediation tasks.

- **PagerDuty & OpsGenie**:
    - Retrieves active alerts, incident timelines, and escalation policies to provide immediate context during triage.
- **Incident.io**:
    - **Client**: `IncidentIoClient` manages requests to `api.incident.io/v2` [integrations/incident_io/client.py]().
    - **Tools**: Fetches structured incident timelines, severity statuses, and custom field data.
- **Jira, Trello & ServiceNow**:
    - **Trello**: Validates credentials via `validate_trello_config` and creates incident tracking cards via `create_trello_card` [tests/integrations/test_trello.py:71-118]().
    - **Jira & ServiceNow**: Integrates ticket creation, status updates, and comment synchronization into automated agent workflows.

Sources: `[tests/integrations/test_trello.py:71-118]`, `[integrations/incident_io/client.py]()`

---

## Summary of Database, Workflow & Incident Integrations

| Platform Category | Key Code Entities & Modules | Responsibility |
| :--- | :--- | :--- |
| **Relational DBs** | `PostgreSQLConfig`, `_get_connection` [integrations/postgresql/__init__.py:43-153]() | Read-only diagnostic execution |
| **Streaming** | `KafkaConfig`, `RabbitMQConfig` [integrations/kafka/__init__.py:35](), [integrations/rabbitmq/__init__.py:52]() | Broker, queue, and topic health |
| **Orchestration** | `PrefectWorkerHealthTool`, `YandexCloudRestClient` [tests/tools/test_prefect_worker_health_tool.py:10](), [integrations/yandex_cloud/rest_client.py:1]() | Pipeline and worker state inspection |
| **Deployment** | `VercelClient`, `VERCEL_API_BASE_URL` [integrations/vercel/client.py:17](), [config/constants/vercel.py:15]() | Deployment status and log streams |
| **Incident Management**| `IncidentIoClient`, `create_trello_card` [integrations/incident_io/client.py](), [tests/integrations/test_trello.py:143]() | Incident timelines and ticketing |

Sources: `[integrations/postgresql/__init__.py:43-153]`, `[integrations/kafka/__init__.py:35]`, `[integrations/rabbitmq/__init__.py:52]`, `[tests/tools/test_prefect_worker_health_tool.py:10]`, `[integrations/yandex_cloud/rest_client.py:1]`, `[integrations/vercel/client.py:17]`, `[config/constants/vercel.py:15]`, `[integrations/incident_io/client.py]`, `[tests/integrations/test_trello.py:143]()`

---

# Page: GitHub Tooling & CI Automation

# GitHub Tooling & CI Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agent_harness/turns/goal_review.py](core/agent_harness/turns/goal_review.py)
- [core/agent_harness/turns/work_outcome.py](core/agent_harness/turns/work_outcome.py)
- [integrations/github/client.py](integrations/github/client.py)
- [integrations/github/envelope.py](integrations/github/envelope.py)
- [integrations/github/helpers.py](integrations/github/helpers.py)
- [integrations/github/rate_limit.py](integrations/github/rate_limit.py)
- [integrations/github/tools/actions.py](integrations/github/tools/actions.py)
- [integrations/github/tools/architecture_issue_tool/tool.py](integrations/github/tools/architecture_issue_tool/tool.py)
- [integrations/github/tools/ci_analytics/failure.py](integrations/github/tools/ci_analytics/failure.py)
- [integrations/github/tools/commits.py](integrations/github/tools/commits.py)
- [integrations/github/tools/community_followup_tool/__init__.py](integrations/github/tools/community_followup_tool/__init__.py)
- [integrations/github/tools/community_followup_tool/mapper.py](integrations/github/tools/community_followup_tool/mapper.py)
- [integrations/github/tools/file_contents.py](integrations/github/tools/file_contents.py)
- [integrations/github/tools/git_deploy_timeline_tool/__init__.py](integrations/github/tools/git_deploy_timeline_tool/__init__.py)
- [integrations/github/tools/issues.py](integrations/github/tools/issues.py)
- [integrations/github/tools/repository.py](integrations/github/tools/repository.py)
- [integrations/github/tools/repository_tree.py](integrations/github/tools/repository_tree.py)
- [integrations/github/tools/search_code.py](integrations/github/tools/search_code.py)
- [integrations/github/tools/work_status_report_tool/__init__.py](integrations/github/tools/work_status_report_tool/__init__.py)
- [tests/core/agent_harness/test_goal_review_structured.py](tests/core/agent_harness/test_goal_review_structured.py)
- [tests/core/agent_harness/turns/test_work_outcome.py](tests/core/agent_harness/turns/test_work_outcome.py)
- [tests/integrations/github/test_evidence_mappers.py](tests/integrations/github/test_evidence_mappers.py)
- [tests/integrations/github/test_rate_limit.py](tests/integrations/github/test_rate_limit.py)
- [tests/integrations/test_github_client.py](tests/integrations/test_github_client.py)
- [tests/tools/test_git_deploy_timeline_tool.py](tests/tools/test_git_deploy_timeline_tool.py)
- [tests/tools/test_github_actions_tool.py](tests/tools/test_github_actions_tool.py)
- [tests/tools/test_github_commits_tool.py](tests/tools/test_github_commits_tool.py)
- [tests/tools/test_github_community_followup_tool.py](tests/tools/test_github_community_followup_tool.py)
- [tests/tools/test_github_file_contents_tool.py](tests/tools/test_github_file_contents_tool.py)
- [tests/tools/test_github_helpers.py](tests/tools/test_github_helpers.py)
- [tests/tools/test_github_repository_tree_tool.py](tests/tools/test_github_repository_tree_tool.py)
- [tests/tools/test_github_search_code_tool.py](tests/tools/test_github_search_code_tool.py)

</details>



## Purpose & Scope

The GitHub integration surface provides OpenSRE with code intelligence, REST client capabilities, rate-limiting protections, repository investigation tools, and automated CI remediation. This page provides a high-level architectural overview of the GitHub client tier, core tool integrations, and MCP bridging. 

For detailed technical documentation on automated repair pipelines, see [CI Repair Loop & CI Fix](#3.6.1). For analytics, health scans, and local git operations, see [CI Analytics, Work Status & Local Git](#3.6.2).

Sources: [integrations/github/client.py:1-40](), [integrations/github/helpers.py:1-16]()

---

## Client & Rate Limiting

OpenSRE interacts with GitHub via a custom REST client and an MCP bridge. The REST client (`GitHubRestClient`) handles pagination safety, request timeouts, retries, and rate limit classification.

*   **Pagination Limits**: To prevent runaway scans on endpoints like issue comments, pagination is capped at a default maximum of 50 pages (`_DEFAULT_PAGINATE_MAX_PAGES`) [integrations/github/client.py:27-33]().
*   **Timeouts & Retries**: Socket operations enforce a strict timeout (`_REQUEST_TIMEOUT_SECONDS = 12`), with configurable GET retries (`_MAX_GET_RETRIES = 2`) for transient network exceptions [integrations/github/client.py:34-44]().
*   **Error Classification**: API errors are caught and typed via `GitHubApiError` and categorized using `GitHubFailureKind` (e.g., rate-limited, unauthorized, not found) [integrations/github/client.py:68-98]().

**GitHub Client & Rate Limiting Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentQuery:'Fetch repository issues'"]
    end

    subgraph "CodeEntitySpace"
        B["GitHubRestClient.request"]
        C["GitHubRestClient.paginate"]
        D["github_failure_kind"]
        E["GitHubApiError"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
```
Sources: [integrations/github/client.py:1-125](), [tests/integrations/test_github_client.py:1-85]()

---

## Repository, Actions, File, Commit & Issue Tools

OpenSRE registers a comprehensive suite of tools backed by the GitHub MCP bridge and REST client. These tools extract structured evidence for the agent harness:

*   **File & Repository Contents**: `get_github_file_contents` retrieves code or configuration files, supporting text resource fallbacks when native structured content is absent [integrations/github/tools/file_contents.py:66-132]().
*   **Actions & Workflows**: `list_github_actions_workflow_runs`, `list_github_actions_run_jobs`, and `get_github_actions_step_log` inspect pipeline failures and extract raw job log lines [integrations/github/tools/actions.py:1-120]().
*   **Commits & Timeline**: `get_git_deploy_timeline` correlates deployment windows with recent commit histories.
*   **Evidence Mapping**: Output payloads are passed through evidence mappers (such as `_map_get_github_file_contents`) to record citeable entries into the investigation catalog [integrations/github/tools/file_contents.py:52-64]().

**GitHub Tool Execution Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentGoal:'Read workflow step failure'"]
    end

    subgraph "CodeEntitySpace"
        B["get_github_actions_step_log"]
        C["resolve_github_mcp_config"]
        D["call_github_mcp_tool"]
        E["normalize_github_tool_result"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
```
Sources: [integrations/github/tools/actions.py:1-120](), [integrations/github/tools/file_contents.py:52-132]()

---

## MCP Bridge & Configuration

The Model Context Protocol (MCP) bridge standardizes tool execution across different transport modes (such as stdio, SSE, or streamable HTTP). 

*   **Credential Resolution**: `resolve_github_token` searches for explicit tokens, environment variables (`GITHUB_MCP_AUTH_TOKEN`, `GITHUB_TOKEN`, `GH_TOKEN`), or integration store grants [integrations/github/client.py:125-134]().
*   **Configuration Merging**: `resolve_github_mcp_config` merges environment-derived configuration baselines with explicit tool-level overrides [integrations/github/helpers.py:102-134]().

Sources: [integrations/github/helpers.py:90-134](), [integrations/github/mcp.py:1-50]()

---

## CI Automation Suites

OpenSRE provides advanced automation suites built on top of the GitHub tooling layer. For deep technical details, refer to the child pages:

1.  **CI Repair Loop & CI Fix**: See [CI Repair Loop & CI Fix](#3.6.1) for information on the automated `ci_repair_loop` worker, supervisor scheduling, root-cause diagnosis via `ci_repair_run`, and the code repair/verification pipeline (`ci_fix`).
2.  **CI Analytics, Work Status & Local Git**: See [CI Analytics, Work Status & Local Git](#3.6.2) for details on `analyze_github_ci_reliability`, CI health scanning, PR sweep execution, work status tracking, and local git integrations.

Sources: [integrations/github/tools/actions.py:1-50]()

---

# Page: CI Repair Loop & CI Fix

# CI Repair Loop & CI Fix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agent_harness/prompts/action/active_skill.py](core/agent_harness/prompts/action/active_skill.py)
- [core/agent_harness/prompts/skills/onboarding-github-ci/a-analyzing-github-ci-performance/SKILL.md](core/agent_harness/prompts/skills/onboarding-github-ci/a-analyzing-github-ci-performance/SKILL.md)
- [core/agent_harness/prompts/skills/onboarding-github-ci/a-analyzing-github-ci-performance/test_workflow.py](core/agent_harness/prompts/skills/onboarding-github-ci/a-analyzing-github-ci-performance/test_workflow.py)
- [core/agent_harness/prompts/skills/onboarding-github-ci/b-scheduling-github-ci-repairs/SKILL.md](core/agent_harness/prompts/skills/onboarding-github-ci/b-scheduling-github-ci-repairs/SKILL.md)
- [core/agent_harness/prompts/skills/onboarding-github-ci/b-scheduling-github-ci-repairs/test_scheduling_workflow.py](core/agent_harness/prompts/skills/onboarding-github-ci/b-scheduling-github-ci-repairs/test_scheduling_workflow.py)
- [core/agent_harness/prompts/skills/onboarding-github-ci/c-delegating-github-ci-repairs/SKILL.md](core/agent_harness/prompts/skills/onboarding-github-ci/c-delegating-github-ci-repairs/SKILL.md)
- [core/agent_harness/prompts/skills/onboarding-github-ci/c-delegating-github-ci-repairs/test_delegating_github_ci_workflow.py](core/agent_harness/prompts/skills/onboarding-github-ci/c-delegating-github-ci-repairs/test_delegating_github_ci_workflow.py)
- [core/agent_harness/task_plan/evidence.py](core/agent_harness/task_plan/evidence.py)
- [docs/integrations/code/github-security-fix.mdx](docs/integrations/code/github-security-fix.mdx)
- [docs/interactive-shell-action-policy.md](docs/interactive-shell-action-policy.md)
- [integrations/git/local.py](integrations/git/local.py)
- [integrations/github/tools/ci_fix/SKILL.md](integrations/github/tools/ci_fix/SKILL.md)
- [integrations/github/tools/ci_fix/context.py](integrations/github/tools/ci_fix/context.py)
- [integrations/github/tools/ci_fix/errors.py](integrations/github/tools/ci_fix/errors.py)
- [integrations/github/tools/ci_fix/runner.py](integrations/github/tools/ci_fix/runner.py)
- [integrations/github/tools/ci_fix/ship.py](integrations/github/tools/ci_fix/ship.py)
- [integrations/github/tools/ci_fix/tool.py](integrations/github/tools/ci_fix/tool.py)
- [integrations/github/tools/ci_fix/verification.py](integrations/github/tools/ci_fix/verification.py)
- [integrations/github/tools/ci_repair_demo/cleanup.py](integrations/github/tools/ci_repair_demo/cleanup.py)
- [integrations/github/tools/ci_repair_demo/seed.py](integrations/github/tools/ci_repair_demo/seed.py)
- [integrations/github/tools/ci_repair_demo/tool.py](integrations/github/tools/ci_repair_demo/tool.py)
- [integrations/github/tools/ci_repair_loop/models.py](integrations/github/tools/ci_repair_loop/models.py)
- [integrations/github/tools/ci_repair_loop/schedule.py](integrations/github/tools/ci_repair_loop/schedule.py)
- [integrations/github/tools/ci_repair_loop/seeded.py](integrations/github/tools/ci_repair_loop/seeded.py)
- [integrations/github/tools/ci_repair_loop/storage.py](integrations/github/tools/ci_repair_loop/storage.py)
- [integrations/github/tools/ci_repair_loop/supervisor.py](integrations/github/tools/ci_repair_loop/supervisor.py)
- [integrations/github/tools/ci_repair_loop/telemetry.py](integrations/github/tools/ci_repair_loop/telemetry.py)
- [integrations/github/tools/ci_repair_loop/tool.py](integrations/github/tools/ci_repair_loop/tool.py)
- [integrations/github/tools/ci_repair_loop/worker.py](integrations/github/tools/ci_repair_loop/worker.py)
- [integrations/github/tools/ci_repair_run/tool.py](integrations/github/tools/ci_repair_run/tool.py)
- [integrations/github/tools/security_fix/branches.py](integrations/github/tools/security_fix/branches.py)
- [integrations/github/tools/security_fix/context.py](integrations/github/tools/security_fix/context.py)
- [integrations/github/tools/security_fix/errors.py](integrations/github/tools/security_fix/errors.py)
- [integrations/github/tools/security_fix/runner.py](integrations/github/tools/security_fix/runner.py)
- [integrations/github/tools/security_fix/ship.py](integrations/github/tools/security_fix/ship.py)
- [integrations/github/tools/security_fix/tool.py](integrations/github/tools/security_fix/tool.py)
- [integrations/github/tools/workflow/models.py](integrations/github/tools/workflow/models.py)
- [tests/core/agent/prompts/test_skills_demo.py](tests/core/agent/prompts/test_skills_demo.py)
- [tests/core/agent_harness/task_plan/test_plan_advance_journey.py](tests/core/agent_harness/task_plan/test_plan_advance_journey.py)
- [tests/integrations/github/test_ci_repair_demo.py](tests/integrations/github/test_ci_repair_demo.py)
- [tests/integrations/github/test_ci_repair_loop.py](tests/integrations/github/test_ci_repair_loop.py)
- [tests/integrations/github/test_ci_repair_root_cause.py](tests/integrations/github/test_ci_repair_root_cause.py)
- [tests/integrations/github/test_run_ci_repair_demo.py](tests/integrations/github/test_run_ci_repair_demo.py)
- [tests/integrations/test_git_commit_identity.py](tests/integrations/test_git_commit_identity.py)
- [tests/integrations/test_git_push_denied_hint.py](tests/integrations/test_git_push_denied_hint.py)
- [tests/tools/test_github_ci_fix.py](tests/tools/test_github_ci_fix.py)
- [tests/tools/test_github_ci_fix_verification.py](tests/tools/test_github_ci_fix_verification.py)
- [tests/tools/test_github_security_fix.py](tests/tools/test_github_security_fix.py)

</details>



## Purpose and Scope

This page covers the architecture, implementation details, and workflow choreography of OpenSRE's automated GitHub CI remediation pipeline. The pipeline detects, analyzes, edits, verifies, and ships code fixes for failing GitHub Actions pull requests and branch builds. 

The subsystem spans several functional modules:
- **`ci_repair_loop`**: Bounded background repair loops, durable run identities, process supervision, leasing storage, and telemetry [integrations/github/tools/ci_repair_loop/worker.py:1](), [integrations/github/tools/ci_repair_loop/supervisor.py:1](), [integrations/github/tools/ci_repair_loop/storage.py:1]().
- **`ci_repair_demo`**: Automated seeding and cleanup of disposable private repositories and failing pull request scenarios [integrations/github/tools/ci_repair_demo/seed.py:1](), [integrations/github/tools/ci_repair_demo/cleanup.py:1]().
- **`ci_repair_run`**: Single-shot root-cause diagnosis for CI failures [integrations/github/tools/ci_repair_run/tool.py:1]().
- **`ci_fix`**: The core action tool, worktree isolation, coding agent runner, check verification polling, and branch shipping [integrations/github/tools/ci_fix/runner.py:1](), [integrations/github/tools/ci_fix/verification.py:1](), [integrations/github/tools/ci_fix/ship.py:1]().
- **`security_fix`**: Automated vulnerability remediation workflow [integrations/github/tools/security_fix/runner.py:1]().
- **`onboarding-github-ci`**: Specialized agent skills that orchestrate the interactive setup and execution of the CI repair suites [core/agent_harness/prompts/skills/onboarding-github-ci/c-delegating-github-ci-repairs/SKILL.md:1]().

Sources: [integrations/github/tools/ci_repair_loop/worker.py:1](), [integrations/github/tools/ci_repair_loop/supervisor.py:1](), [integrations/github/tools/ci_repair_loop/storage.py:1](), [integrations/github/tools/ci_repair_demo/seed.py:1](), [integrations/github/tools/ci_repair_demo/cleanup.py:1](), [integrations/github/tools/ci_repair_run/tool.py:1](), [integrations/github/tools/ci_fix/runner.py:1](), [integrations/github/tools/ci_fix/verification.py:1](), [integrations/github/tools/ci_fix/ship.py:1](), [integrations/github/tools/security_fix/runner.py:1](), [core/agent_harness/prompts/skills/onboarding-github-ci/c-delegating-github-ci-repairs/SKILL.md:1]()

---

## Durable CI Repair Loop (`ci_repair_loop`)

The CI repair loop provides ongoing execution monitoring for pull requests. It ensures that a single active repair run persists across process restarts, enforcing strict resource reservation and deadlines.

### Data Models & State Management

Each repair lifecycle is represented by `RepairRun`, tracked via `RepairStatus` (`queued`, `running`, `succeeded`, `failed`, `timed_out`, `cancelled`), and stored durably on disk [integrations/github/tools/ci_repair_loop/models.py:18-77]():

```
+-----------------------------------------------------------------+
|                         RepairStatus                            |
|  QUEUED --> RUNNING --> [SUCCEEDED | FAILED | TIMED_OUT | CANCELLED]
+-----------------------------------------------------------------+
```

- `RepairRun` maintains fields such as `id`, `owner`, `repo`, `actor`, `actor_id`, `deadline`, `pr_number`, `attempts`, `fast_checks`, `seeded_head`, `coding_agent`, and a monotonic `phase_seconds` dictionary [integrations/github/tools/ci_repair_loop/models.py:27-77]().
- `RepairStore` manages thread-safe JSON serialization protected by file locking (`.execution.lock`) to prevent split-brain execution across concurrent worker processes [tests/integrations/github/test_ci_repair_loop.py:68-83]().

Sources: [integrations/github/tools/ci_repair_loop/models.py:18-77](), [tests/integrations/github/test_ci_repair_loop.py:68-83]()

### Supervisor & Worker Architecture

The supervisor process (`integrations/github/tools/ci_repair_loop/supervisor.py`) polls scheduled tasks, claims repair runs via `RepairStore`, and spawns isolated worker subprocesses (`integrations/github/tools/ci_repair_loop/worker.py`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      Supervisor[""CI Repair Supervisor""]
      Worker[""Isolated Repair Worker""]
      Store[""Durable Execution Store""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      SuperviseMethod[""supervisor._supervise()""]
      RepairStoreMethod[""RepairStore.reserve()""]
      WorkerFn[""worker._repair()""]
      VerifyFn[""worker._verify_green()""]
    end

    Supervisor --> SuperviseMethod
    SuperviseMethod --> RepairStoreMethod
    SuperviseMethod --> WorkerFn
    WorkerFn --> VerifyFn
```

- `RepairStore.reserve()` enforces single-run invariants: if multiple threads or processes attempt to claim runs for different GitHub accounts or overlapping scopes, validation errors are raised [tests/integrations/github/test_ci_repair_loop.py:67-83]().
- `supervisor._supervise()` monitors worker execution against strict deadlines (e.g., 10-minute timeout budgets), issuing termination signals to worker trees if thresholds are breached [tests/integrations/github/test_ci_repair_loop.py:131-148]().
- `_verify_green()` checks PR status check rollups using `wait_for_pr_checks()` before marking an execution as successfully repaired [integrations/github/tools/ci_repair_loop/worker.py:110-147]().

Sources: [tests/integrations/github/test_ci_repair_loop.py:67-148](), [integrations/github/tools/ci_repair_loop/worker.py:110-147]()

---

## CI Repair Demo Seeding & Cleanup (`ci_repair_demo`)

To evaluate or onboard users without risking production codebases, OpenSRE includes a complete demo seeding and cleanup framework (`integrations/github/tools/ci_repair_demo/`).

### Seeding Workflow

The `seed_ci_repair_demo` tool creates or reuses a private demo repository (`opensre-ci-repair-demo-<suffix>`), commits a passing test suite on `main`, introduces a failing commit on `demo/failing-ci` (altering `calculator.py` subtraction logic), opens a pull request, and waits for GitHub Actions failure confirmation [integrations/github/tools/ci_repair_demo/seed.py:32-60], [integrations/github/tools/ci_repair_demo/tool.py:94-136]().

```
+-----------------------------------------------------------------+
|                    seed_ci_repair_demo                          |
|  1. Check/Create Private Repo (404-triggered)                   |
|  2. Commit Passing Base (calculator.py, test_calculator.py)     |
|  3. Commit Failing Delta (demo/failing-ci branch)               |
|  4. Open Pull Request & Wait for Actions Failure                |
+-----------------------------------------------------------------+
```

- `seed_demo()` checks repository existence and handles refusal exceptions (`DemoRefused`) when permissions or naming conventions are invalid [integrations/github/tools/ci_repair_demo/seed.py:117-156]().
- `finish_ci_repair_demo()` writes evidence bundles under `~/.opensre/demo-results/`, removes the associated scheduled task, and leaves the GitHub repository intact [integrations/github/tools/ci_repair_demo/tool.py:148-173]().

Sources: [integrations/github/tools/ci_repair_demo/seed.py:32-156](), [integrations/github/tools/ci_repair_demo/tool.py:94-173]()

---

## Root-Cause Analysis (`ci_repair_run`)

The `ci_repair_run` module provides root-cause investigation tools (`integrations/github/tools/ci_repair_run/tool.py`) that inspect failed GitHub Actions workflows, examine job log excerpts, and synthesize diagnostic summaries. It queries failing check annotations and parses stack traces without invoking full remediation loops.

Sources: [integrations/github/tools/ci_repair_run/tool.py:1]()

---

## CI Fix Engine, Verification & Shipping (`ci_fix`)

The `ci_fix` subsystem implements the core remediation engine used by both interactive shell users and background repair loops.

### Execution Flow & Verification Pipeline

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      FixTool[""GitHub PR CI Fix Action Tool""]
      ContextGatherer[""Context Assembler""]
      CodingAgent[""Coding Agent Execution""]
      Verifier[""Check Poller & Verifier""]
      Shipper[""Branch Pusher""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      ToolFn[""fix_github_pr_ci()""]
      ContextFn[""gather_ci_fix_context()""]
      RunnerFn[""run_ci_fix()""]
      VerifyFn[""wait_for_pr_checks()""]
      ShipFn[""push_ci_fix()""]
    end

    FixTool --> ToolFn
    ToolFn --> ContextFn
    ContextFn --> RunnerFn
    RunnerFn --> VerifyFn
    VerifyFn --> ShipFn
```

- **Context Gathering**: `gather_ci_fix_context()` retrieves pull request metadata, head SHA, base branch, and failing checks (`FailingCheck` dataclass containing log excerpts and workflow run IDs) [integrations/github/tools/ci_fix/context.py:30-31](), [tests/tools/test_github_ci_fix.py:88-110]().
- **Noop Handling**: If an evaluated PR contains no failing checks, `fix_github_pr_ci` returns an early `noop` work outcome without invoking a coding agent [tests/tools/test_github_ci_fix.py:113-154]().
- **Worktree Isolation**: `create_branch_worktree()` establishes a isolated git workspace for agents to apply edits [integrations/github/tools/ci_fix/worktree.py:53]().
- **Verification**: `wait_for_pr_checks()` polls GitHub Actions check runs using configurable registration, settle, and poll intervals (`CheckState.PASSED`, `CheckState.FAILED`, `CheckState.TIMED_OUT`) [integrations/github/tools/ci_fix/verification.py:46-52]().
- **Shipping**: `push_ci_fix()` commits local changes and pushes to the PR branch head [integrations/github/tools/ci_fix/ship.py:40]().

Sources: [integrations/github/tools/ci_fix/context.py:30-31](), [integrations/github/tools/ci_fix/worktree.py:53](), [integrations/github/tools/ci_fix/verification.py:46-52](), [integrations/github/tools/ci_fix/ship.py:40](), [tests/tools/test_github_ci_fix.py:88-154]()

---

## Security Fix Subsystem (`security_fix`)

The `security_fix` package (`integrations/github/tools/security_fix/`) provides automated vulnerability remediation. It scans static analysis reports, CVE findings, or dependency alerts, isolates affected files in ephemeral worktrees, prompts coding agents to apply patches, and pushes secure updates via `push_security_fix` [integrations/github/tools/security_fix/runner.py:1](), [integrations/github/tools/security_fix/tool.py:1](), [integrations/github/tools/security_fix/ship.py:1]().

Sources: [integrations/github/tools/security_fix/runner.py:1](), [integrations/github/tools/security_fix/tool.py:1](), [integrations/github/tools/security_fix/ship.py:1]()

---

## Onboarding GitHub CI Skills (`onboarding-github-ci`)

The skills system drives agentic interactions during user onboarding. Located under `core/agent_harness/prompts/skills/onboarding-github-ci/`, three specialized child skills orchestrate the CI repair workflow [tests/core/agent/prompts/test_skills_demo.py:35-54]():

| Skill Name | Directory Prefix | Purpose |
| :--- | :--- | :--- |
| `analyzing-github-ci-performance` | `a-analyzing-github-ci-performance/` | Computes 30-day CI metrics tables, failure rates, and developer wait times [core/agent_harness/prompts/skills/onboarding-github-ci/a-analyzing-github-ci-performance/SKILL.md:1-22](). |
| `scheduling-github-ci-repairs` | `b-scheduling-github-ci-repairs/` | Sets up ongoing background monitoring of open PRs and configures local repair loops [core/agent_harness/prompts/skills/onboarding-github-ci/b-scheduling-github-ci-repairs/SKILL.md:1-22](). |
| `delegating-github-ci-repairs` | `c-delegating-github-ci-repairs/` | Prepares hosted gateways and delegates bounded remote CI repairs to OpenSRE Cloud [core/agent_harness/prompts/skills/onboarding-github-ci/c-delegating-github-ci-repairs/SKILL.md:1-19](). |

- Each skill enforces explicit task progression via `update_plan` tool calls rather than brittle text headers [tests/core/agent/prompts/test_skills_demo.py:141-159]().
- Tests ensure that master menus route correctly to child skills without bypassing prerequisite checks [tests/core/agent/prompts/test_skills_demo.py:46-90]().

Sources: [tests/core/agent/prompts/test_skills_demo.py:35-159](), [core/agent_harness/prompts/skills/onboarding-github-ci/a-analyzing-github-ci-performance/SKILL.md:1-22](), [core/agent_harness/prompts/skills/onboarding-github-ci/b-scheduling-github-ci-repairs/SKILL.md:1-22](), [core/agent_harness/prompts/skills/onboarding-github-ci/c-delegating-github-ci-repairs/SKILL.md:1-19]()

---

# Page: CI Analytics, Work Status & Local Git

# CI Analytics, Work Status & Local Git

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/scheduler.py](config/constants/scheduler.py)
- [docs/platform/cron.mdx](docs/platform/cron.mdx)
- [infrastructure/scheduling/scheduler/cron_expression.py](infrastructure/scheduling/scheduler/cron_expression.py)
- [infrastructure/scheduling/scheduler/previous_runs.py](infrastructure/scheduling/scheduler/previous_runs.py)
- [integrations/github/repair_outcomes.py](integrations/github/repair_outcomes.py)
- [integrations/github/tools/ci_analytics/analysis.py](integrations/github/tools/ci_analytics/analysis.py)
- [integrations/github/tools/ci_analytics/collector.py](integrations/github/tools/ci_analytics/collector.py)
- [integrations/github/tools/ci_analytics/loop.py](integrations/github/tools/ci_analytics/loop.py)
- [integrations/github/tools/ci_analytics/metrics.py](integrations/github/tools/ci_analytics/metrics.py)
- [integrations/github/tools/ci_analytics/models.py](integrations/github/tools/ci_analytics/models.py)
- [integrations/github/tools/ci_analytics/render.py](integrations/github/tools/ci_analytics/render.py)
- [integrations/github/tools/ci_analytics/tool.py](integrations/github/tools/ci_analytics/tool.py)
- [integrations/github/tools/github_cli/runner.py](integrations/github/tools/github_cli/runner.py)
- [integrations/github/tools/work_status.py](integrations/github/tools/work_status.py)
- [integrations/manual_loop_runner.py](integrations/manual_loop_runner.py)
- [integrations/scheduled_outcomes.py](integrations/scheduled_outcomes.py)
- [surfaces/cli/commands/work.py](surfaces/cli/commands/work.py)
- [surfaces/shared/terminal/tables/tables.py](surfaces/shared/terminal/tables/tables.py)
- [tests/cli/test_work_command.py](tests/cli/test_work_command.py)
- [tests/integrations/github/test_ci_analytics_snapshots.py](tests/integrations/github/test_ci_analytics_snapshots.py)
- [tests/integrations/test_manual_loop_runner.py](tests/integrations/test_manual_loop_runner.py)
- [tests/scheduler/test_cron_expression.py](tests/scheduler/test_cron_expression.py)
- [tests/scheduler/test_previous_runs.py](tests/scheduler/test_previous_runs.py)
- [tests/scheduler/test_work_outcomes.py](tests/scheduler/test_work_outcomes.py)
- [tests/shared/terminal/test_command_output_indent.py](tests/shared/terminal/test_command_output_indent.py)
- [tests/tools/test_ci_reliability_loop.py](tests/tools/test_ci_reliability_loop.py)
- [tests/tools/test_github_ci_analytics.py](tests/tools/test_github_ci_analytics.py)
- [tests/tools/test_github_cli.py](tests/tools/test_github_cli.py)
- [tests/tools/test_github_workflow_tools.py](tests/tools/test_github_workflow_tools.py)
- [tests/tools/test_scheduled_loops.py](tests/tools/test_scheduled_loops.py)
- [tests/tools/test_work_items_tools.py](tests/tools/test_work_items_tools.py)
- [tools/system/scheduled_loops/tool.py](tools/system/scheduled_loops/tool.py)
- [tools/system/work_items/tool.py](tools/system/work_items/tool.py)

</details>



This leaf page documents Section 3.6.2 of the OpenSRE codebase, covering the GitHub CI reliability analytics pipeline (`analyze_github_ci_reliability`), recurring CI health scans, pull-request sweep runners, structured work outcomes, durable work items, and local git operations alongside the `github_cli` execution runner.

---

## 1. CI Reliability Analytics Pipeline (`analyze_github_ci_reliability`)

The `analyze_github_ci_reliability` tool provides read-only KPIs, failure classification, and developer blocked-time metrics for a specified GitHub repository over a configurable sliding window (defaulting to 30 days) [integrations/github/tools/ci_analytics/tool.py:1-73]().

### Core Subsystems and Data Flow

The analytics engine is structured into distinct modular components under `integrations/github/tools/ci_analytics/`:
- **Collector (`collector.py`)**: Queries GitHub Actions workflow runs and pull requests via the REST client, parsing timestamps, attempts, durations, and head SHAs [tests/tools/test_github_ci_analytics.py:21-35]().
- **Analysis & Metrics (`analysis.py`, `metrics.py`)**: Computes branch red-hours, union outage times, and classifies workflow failures into reliability faults versus upstream source issues [tests/tools/test_github_ci_analytics.py:22-29]().
- **Failure Classification (`failure.py`)**: Differentiates infrastructure/CI agent failures from code-level test failures by tracking whether commits recovered on the same SHA or required new code pushes [integrations/github/tools/ci_analytics/tool.py:37-40]().
- **Rendering (`render.py`)**: Formats markdown reports, comparison figures, peer benchmarks, and key results payloads [integrations/github/tools/ci_analytics/tool.py:50-58]().
- **Snapshots (`snapshots.py`)**: Persists JSON snapshots of computed reports to disk (`snapshot_root()`) to support instantaneous read-only retrieval without querying GitHub API limits [integrations/github/tools/ci_analytics/tool.py:59-65]().

```mermaid
graph TD
    User["User / Agent Turn"] -->|Call| Tool["analyze_github_ci_reliability()"]
    Tool -->|Read Token & Scope| TokenCheck["resolved_github_rest_token()"]
    TokenCheck -->|Fetch Live Runs| Collector["collect_runs()"]
    Collector -->|Workflow Runs & PRs| Analyzer["analyze_repository()"]
    Analyzer -->|Classify Failures| Metrics["compute_report() / classify_failures()"]
    Metrics -->|Generate Output| Render["render_markdown()"]
    Analyzer -->|Persist State| Snapshot["write_snapshot()"]
    Render -->|Return Text & Evidence| User

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class Tool,Analyzer,Collector,Metrics,Render,Snapshot default;
```
*Figure 1: Data flow bridging natural language invocation to `analyze_github_ci_reliability` internal Python functions.*

### Prefetching and Snapshot Resolution
To minimize latency during interactive agent turns, `prefetch_ci_analysis()` runs asynchronous background fetches using cached tokens from `resolved_integrations` [integrations/github/tools/ci_analytics/tool.py:95-123](). If a fresh snapshot exists on disk, `report_text_from_snapshot()` bypasses network calls entirely, returning cached markdown reports [integrations/github/tools/ci_analytics/tool.py:173-187]().

Sources:
- `integrations/github/tools/ci_analytics/tool.py:1-187`
- `tests/tools/test_github_ci_analytics.py:1-39`

---

## 2. CI Reliability Loop & Health Scan

OpenSRE supports recurring automated checks through cron-driven manual loops configured for repository-scoped CI health scans [integrations/github/tools/ci_analytics/loop.py:1-45]().

### Scheduled CI Reliability Loops

The reliability loop is created via `schedule_ci_reliability_loop()`, which ensures idempotency by checking existing tasks in the scheduler store [integrations/github/tools/ci_analytics/loop.py:94-143](). 

- **Delivery Pinned**: Deliveries are strictly bound to `Provider.INTERACTIVE_SHELL` (or local storage channels) to prevent accidental posting to public chat channels [integrations/github/tools/ci_analytics/loop.py:46-110]().
- **Deterministic Builder**: Unlike standard LLM chat turns, scheduled report loops can invoke `build_report()` directly without executing model turns, ensuring reliable formatting and verifiable figures [integrations/github/tools/ci_analytics/loop.py:146-184]().

```bash
# Add a read-only CI health scan for a repository
opensre cron add --kind recurring_skill --skill reporting-github-ci-failures \
  --cron "0 8 * * mon-fri" --tz Europe/London --provider slack --owner Tracer-Cloud --repo opensre --branch main
```
[docs/platform/cron.mdx:44-48]()

Sources:
- `integrations/github/tools/ci_analytics/loop.py:1-184`
- `tests/tools/test_ci_reliability_loop.py:1-172`
- `docs/platform/cron.mdx:40-49`

---

## 3. PR Sweep Runner & Scheduled Outcomes

Scheduled agent loops and pull-request sweep runners utilize `ScheduledOutcomes` to track structured work verification across tool execution turns [integrations/scheduled_outcomes.py:1-40]().

### Execution Outcomes and State Machine

When tools execute during a scheduled tick, their execution results and payload data are intercepted by `ScheduledOutcomes.observe()` [integrations/scheduled_outcomes.py:41-60](). The `ScheduledOutcomes.report()` method evaluates final turn results and classifies the outcome [integrations/scheduled_outcomes.py:61-136]():

```mermaid
graph TD
    TaskExec["execute_task()"] --> RunLoop["run_manual_prompt_loop()"]
    RunLoop --> ToolCall["execute_tool_calls()"]
    ToolCall --> Observe["ScheduledOutcomes.observe()"]
    Observe --> CheckOutcome{"Has WorkOutcome?"}
    CheckOutcome -->|Yes| ParseModel["WorkOutcome.model_validate()"]
    CheckOutcome -->|No| CheckError["Check Tool Error / Remote Write"]
    ParseModel --> BuildReport["ScheduledOutcomes.report()"]
    CheckError --> BuildReport
    BuildReport --> TaskReport["TaskReport & Schedule Status"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class TaskExec,RunLoop,ToolCall,Observe,ParseModel,BuildReport,TaskReport default;
```
*Figure 2: Execution pipeline mapping task scheduling, tool observation, and outcome reporting.*

### Unrepairable Targets & Schedule Pausing
Certain error kinds (such as `unsupported_pr_branch`, `pr_not_open`, and `merge_decision_required`) are categorized under `NON_RETRYABLE_WORK_ERROR_KINDS` [config/constants/scheduler.py:33-35]() in `config/constants/scheduler.py`. When encountered in a bound target loop, `ScheduledOutcomes` pauses the schedule automatically (`stop_schedule = True`) to prevent infinite retry loops on permanently blocked PRs [integrations/scheduled_outcomes.py:87-89, 134-136](). In unbound sweeps, such targets are skipped while maintaining the schedule for other healthy PRs [tests/scheduler/test_work_outcomes.py:29-36]().

Sources:
- `config/constants/scheduler.py:1-58`
- `integrations/manual_loop_runner.py:1-151`
- `integrations/scheduled_outcomes.py:1-139`
- `tests/integrations/test_manual_loop_runner.py:1-169`
- `tests/scheduler/test_work_outcomes.py:1-177`

---

## 4. Work Status & Durable Work Items

The work items subsystem (`tools/system/work_items/` and `integrations/github/work_status.py`) bridges GitHub issue tracking with internal durable engineering task management [integrations/github/tools/work_status.py:1-50]().

### Issue Normalization & Classification
`list_github_work_items` queries GitHub repository issues and categorizes them into actionable work statuses [integrations/github/tools/work_status.py:147-194]():

| Work Status | Criteria | Description |
| :--- | :--- | :--- |
| `taken` | Assignees present | Issues assigned to developers or agents. |
| `up_for_grabs` | No assignees + matching labels (`help wanted`, `good first issue`, `agent-ready`) | Open issues available for pickup. |
| `unassigned` | No assignees + no help labels | Unclaimed backlog issues. |

[integrations/github/tools/work_status.py:77-97]()

### Durable Task Management (`work_task_add`)
The `work_task_add` agent tool allows creating durable human tasks, todos, and timed reminders [tools/system/work_items/tool.py:64-150](). It supports priority assignment, due dates, and channel fan-out delivery targeting via `channel_targets` [tools/system/work_items/tool.py:94-132]().

Sources:
- `integrations/github/tools/work_status.py:1-194`
- `tools/system/work_items/tool.py:1-179`

---

## 5. Local Git Operations & `github_cli` Runner

OpenSRE provides git repository awareness and CLI integration primitives to inspect local workspaces and execute GitHub CLI (`gh`) commands securely [integrations/github/repo_scope.py]().

- **Repository Scope Detection**: `detect_git_remote_repo_scope()` automatically identifies repository owners and names from local `.git` remote configurations [integrations/github/tools/ci_analytics/tool.py:29]().
- **CLI Runner**: The `github_cli` tool executes gh subcommands within sandboxed environment parameters, capturing structured JSON payloads or reporting execution errors safely [tests/scheduler/test_work_outcomes.py:103-106]().

Sources:
- `integrations/github/tools/work_status.py:1-31`
- `tests/scheduler/test_work_outcomes.py:103-106`

---

# Page: Integrations & Configuration

# Integrations & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/account.py](config/account.py)
- [config/constants/billing.py](config/constants/billing.py)
- [config/constants/tool_params.py](config/constants/tool_params.py)
- [gateway/core/billing/credits_client.py](gateway/core/billing/credits_client.py)
- [gateway/core/billing/turn_metering.py](gateway/core/billing/turn_metering.py)
- [gateway/tests/billing/test_credits_client.py](gateway/tests/billing/test_credits_client.py)
- [gateway/tests/billing/test_credits_smoke.py](gateway/tests/billing/test_credits_smoke.py)
- [gateway/tests/billing/test_turn_metering.py](gateway/tests/billing/test_turn_metering.py)
- [gateway/tests/runtime/test_concurrency_gate.py](gateway/tests/runtime/test_concurrency_gate.py)
- [gateway/tests/test_turn_admission_on_hosted_llm.py](gateway/tests/test_turn_admission_on_hosted_llm.py)
- [gateway/tests/web/test_webapp_alerts.py](gateway/tests/web/test_webapp_alerts.py)
- [infrastructure/alert_intake.py](infrastructure/alert_intake.py)
- [infrastructure/turn_host/concurrency.py](infrastructure/turn_host/concurrency.py)
- [integrations/_catalog_impl.py](integrations/_catalog_impl.py)
- [integrations/catalog.py](integrations/catalog.py)
- [integrations/cli.py](integrations/cli.py)
- [integrations/effective_models.py](integrations/effective_models.py)
- [integrations/registry.py](integrations/registry.py)
- [integrations/store.py](integrations/store.py)
- [surfaces/shared/doctor_checks.py](surfaces/shared/doctor_checks.py)
- [tests/cli/test_integrations.py](tests/cli/test_integrations.py)
- [tests/cli/test_integrations_setup_github.py](tests/cli/test_integrations_setup_github.py)
- [tests/config/test_account_gateway_llm_route.py](tests/config/test_account_gateway_llm_route.py)
- [tests/config/test_constants.py](tests/config/test_constants.py)
- [tests/infrastructure/test_alert_intake.py](tests/infrastructure/test_alert_intake.py)
- [tests/integrations/test_catalog_multi_instance.py](tests/integrations/test_catalog_multi_instance.py)
- [tests/integrations/test_cli_spec_setup.py](tests/integrations/test_cli_spec_setup.py)
- [tests/integrations/test_configured_integration_services.py](tests/integrations/test_configured_integration_services.py)
- [tests/integrations/test_registry.py](tests/integrations/test_registry.py)
- [tests/integrations/test_registry_invariants.py](tests/integrations/test_registry_invariants.py)
- [tests/integrations/test_setup_spec_env_round_trip.py](tests/integrations/test_setup_spec_env_round_trip.py)

</details>



OpenSRE acts as the connective tissue between automated AI investigations and the broader observability, cloud, and communication ecosystem. The `integrations/` directory and `config/` package manage over 80+ vendor integrations, secure credential resolution, configuration constants, and environment synchronization.

This parent page provides a high-level architectural overview of the integration and configuration subsystems. For deep technical details, refer to the child pages:
- [Integration Registry, Catalog & Config Models](#4.1) — Covers `integrations/registry.py`, catalog implementation, `IntegrationSpec`, multi-instance configuration, and `StrictConfigModel` models.
- [Onboarding Wizard & Credential Management](#4.2) — Covers `surfaces/cli/wizard`, onboarding flows, validators, LLM credential setup, environment file sync, and account authentication.
- [Verification, Health & Delivery Adapters](#4.3) — Covers verifier registries, health tables, doctor checks, and outbound messaging adapters (Slack, Telegram, Discord, SMTP, etc.).
- [MCP Bridges & LLM CLI Adapters](#4.4) — Covers Model Context Protocol (MCP) bridges and LLM CLI tool adapters (`integrations/llm_cli/`).

---

### Core Architecture & Big Picture

The integration and configuration subsystem bridges raw credentials and environment variables into strongly-typed runtime models used by tools, agents, and gateways. 

```mermaid
graph TD
    subgraph "Configuration & Credential Sources"
        Env[".env / Environment Variables"]
        Store["~/.opensre/integrations.json"]
        Keyring["OS Keyring / Secrets Backends"]
    end

    subgraph "Catalog & Resolution Layer [integrations/]"
        CatalogImpl["integrations/_catalog_impl.py"]
        CatalogFacade["integrations/catalog.py"]
        Registry["integrations/registry.py (IntegrationSpec)"]
        EffectiveModels["integrations/effective_models.py (StrictConfigModel)"]
    end

    subgraph "Consumers"
        Tools["Tool Execution Layer"]
        Gateway["gateway/ (TurnRunner & Transports)"]
        Verify["Verification & Doctor Checks"]
    end

    Env -->|load_env_integrations| CatalogImpl
    Store -->|load_integrations| CatalogImpl
    Keyring -->|hydrate secrets| CatalogImpl
    CatalogImpl --> Registry
    CatalogImpl --> CatalogFacade
    CatalogFacade --> EffectiveModels
    EffectiveModels --> Tools
    EffectiveModels --> Gateway
    EffectiveModels --> Verify
```

Sources:
[integrations/registry.py:1-27]() [integrations/_catalog_impl.py:1-10]() [integrations/catalog.py:30-87]()

---

### The `config/` Package & Credential Resolution

The `config/` package manages package-level constants, environment variable mappings, account states, and credential storage backends without introducing circular dependencies with runtime packages [tests/config/test_constants.py:143-156]().

- **Constants & Environment Mapping**: Vendor-specific environment variable names (e.g., `GRAFANA_INSTANCE_URL_ENV`, `DATADOG_API_KEY_ENV`) are isolated in modular files under `config/constants/`.
- **Account & Billing State**: Account tokens and organization scopes (such as `organization_id()` and `agent_bearer_token()`) are resolved via `config/account.py` and metered through billing clients [gateway/core/billing/credits_client.py:28-35]().
- **Resolution Flow**: When a tool or service initializes, `resolve_effective_integrations()` [integrations/catalog.py:73-87]() merges on-disk JSON store configurations (`~/.opensre/integrations.json`) with environment variables, validating them against strict Pydantic models.

```mermaid
flowchart LR
    ConfigVars["config/constants/"] --> EnvSync["config/env_file.py"]
    AccountState["config/account.py"] --> CreditsClient["gateway/core/billing/credits_client.py"]
    LocalJsonStore["~/.opensre/integrations.json"] --> CatalogResolve["integrations/catalog.py"]
    EnvSync --> CatalogResolve
    CatalogResolve --> StrictModel["StrictConfigModel (integrations/effective_models.py)"]
```

Sources:
[tests/config/test_constants.py:1-40]() [integrations/catalog.py:73-87]() [gateway/core/billing/credits_client.py:28-35]()

---

### Summary of Child Pages

* **[Integration Registry, Catalog & Config Models](#4.1)**: Explores `integrations/registry.py`, `IntegrationSpec` definitions, multi-instance instance resolution, and `StrictConfigModel` schema definitions.
* **[Onboarding Wizard & Credential Management](#4.2)**: Covers `surfaces/cli/wizard`, interactive onboarding flows, HTTP health probes, and secret synchronization.
* **[Verification, Health & Delivery Adapters](#4.3)**: Details the verifier subsystem (`integrations/verify.py`), doctor checks, and outbound notification adapters.
* **[MCP Bridges & LLM CLI Adapters](#4.4)**: Examines MCP transports and LLM coding agent adapters under `integrations/llm_cli/`.

Sources:
[integrations/registry.py:1-30]() [integrations/cli.py:1-15]()

---

# Page: Integration Registry, Catalog & Config Models

# Integration Registry, Catalog & Config Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [infrastructure/harness_providers/__init__.py](infrastructure/harness_providers/__init__.py)
- [infrastructure/harness_providers/cli_llm.py](infrastructure/harness_providers/cli_llm.py)
- [infrastructure/harness_providers/integration_resolution.py](infrastructure/harness_providers/integration_resolution.py)
- [integrations/_catalog_impl.py](integrations/_catalog_impl.py)
- [integrations/_validation_helpers.py](integrations/_validation_helpers.py)
- [integrations/argocd/client.py](integrations/argocd/client.py)
- [integrations/catalog.py](integrations/catalog.py)
- [integrations/cli.py](integrations/cli.py)
- [integrations/config_models.py](integrations/config_models.py)
- [integrations/coralogix/client.py](integrations/coralogix/client.py)
- [integrations/discord/__init__.py](integrations/discord/__init__.py)
- [integrations/effective_models.py](integrations/effective_models.py)
- [integrations/google_docs/tools/__init__.py](integrations/google_docs/tools/__init__.py)
- [integrations/harness_adapters.py](integrations/harness_adapters.py)
- [integrations/honeycomb/client.py](integrations/honeycomb/client.py)
- [integrations/honeycomb/config.py](integrations/honeycomb/config.py)
- [integrations/honeycomb/setup.py](integrations/honeycomb/setup.py)
- [integrations/honeycomb/tools/__init__.py](integrations/honeycomb/tools/__init__.py)
- [integrations/honeycomb/verifier.py](integrations/honeycomb/verifier.py)
- [integrations/jira/client.py](integrations/jira/client.py)
- [integrations/pipedream/__init__.py](integrations/pipedream/__init__.py)
- [integrations/pipedream/connect.py](integrations/pipedream/connect.py)
- [integrations/pipedream/proxy.py](integrations/pipedream/proxy.py)
- [integrations/pipedream/tools/__init__.py](integrations/pipedream/tools/__init__.py)
- [integrations/pipedream/tools/pipedream_tool/__init__.py](integrations/pipedream/tools/pipedream_tool/__init__.py)
- [integrations/pipedream/tools/pipedream_tool/tool.py](integrations/pipedream/tools/pipedream_tool/tool.py)
- [integrations/registry.py](integrations/registry.py)
- [integrations/smtp/__init__.py](integrations/smtp/__init__.py)
- [integrations/store.py](integrations/store.py)
- [integrations/twilio/__init__.py](integrations/twilio/__init__.py)
- [integrations/webapp_vault.py](integrations/webapp_vault.py)
- [integrations/whatsapp/__init__.py](integrations/whatsapp/__init__.py)
- [surfaces/shared/doctor_checks.py](surfaces/shared/doctor_checks.py)
- [surfaces/shared/terminal/output/boundary.py](surfaces/shared/terminal/output/boundary.py)
- [tests/cli/test_integrations.py](tests/cli/test_integrations.py)
- [tests/cli/test_integrations_setup_github.py](tests/cli/test_integrations_setup_github.py)
- [tests/infrastructure/integrations/test_resolution.py](tests/infrastructure/integrations/test_resolution.py)
- [tests/infrastructure/observability/test_adapters.py](tests/infrastructure/observability/test_adapters.py)
- [tests/integrations/argocd/test_client.py](tests/integrations/argocd/test_client.py)
- [tests/integrations/honeycomb/test_client.py](tests/integrations/honeycomb/test_client.py)
- [tests/integrations/test_catalog_multi_instance.py](tests/integrations/test_catalog_multi_instance.py)
- [tests/integrations/test_catalog_silent_fallback_elimination.py](tests/integrations/test_catalog_silent_fallback_elimination.py)
- [tests/integrations/test_cli_spec_setup.py](tests/integrations/test_cli_spec_setup.py)
- [tests/integrations/test_config_validation.py](tests/integrations/test_config_validation.py)
- [tests/integrations/test_configured_integration_services.py](tests/integrations/test_configured_integration_services.py)
- [tests/integrations/test_discord.py](tests/integrations/test_discord.py)
- [tests/integrations/test_harness_adapter_wiring.py](tests/integrations/test_harness_adapter_wiring.py)
- [tests/integrations/test_harness_providers_install.py](tests/integrations/test_harness_providers_install.py)
- [tests/integrations/test_jira_search_and_factory.py](tests/integrations/test_jira_search_and_factory.py)
- [tests/integrations/test_registry.py](tests/integrations/test_registry.py)
- [tests/integrations/test_registry_invariants.py](tests/integrations/test_registry_invariants.py)
- [tests/integrations/test_rocketchat.py](tests/integrations/test_rocketchat.py)
- [tests/integrations/test_setup_spec_env_round_trip.py](tests/integrations/test_setup_spec_env_round_trip.py)
- [tests/integrations/test_smtp.py](tests/integrations/test_smtp.py)
- [tests/integrations/test_vendor_first_layout.py](tests/integrations/test_vendor_first_layout.py)
- [tests/tools/test_honeycomb_traces_tool.py](tests/tools/test_honeycomb_traces_tool.py)

</details>



## Purpose and Scope

The integrations subsystem in OpenSRE consolidates, classifies, and validates external service credentials at runtime. This guarantees that downstream investigation pipeline nodes, execution tools, and agent harnesses operate with uniformly structured, correctly validated integration configurations.

This page covers:
- The central integration registry (`integrations/registry.py`) and canonical metadata via `IntegrationSpec` [integrations/registry.py:10-27]().
- The public catalog facade (`integrations/catalog.py`) and normalization implementation (`integrations/_catalog_impl.py`).
- Setup specifications and interactive configuration flows (`integrations/setup_flow.py`).
- Multi-instance support and typed configuration models built on `StrictConfigModel` (`integrations/config_models.py` and `integrations/effective_models.py`).
- The local credential store (`integrations/store.py`).
- Harness adapters and integration resolution providers (`integrations/harness_adapters.py` and `infrastructure/harness_providers/integration_resolution.py`).

---

## Runtime Resolution Priority & Data Flow

At runtime, OpenSRE aggregates integration configurations from multiple sources according to a strict precedence order:

1. **Local Environment Variables**: Shell environment and local `.env` values override stored credentials.
2. **Local Credential Store**: Persisted configurations stored locally at `~/.opensre/integrations.json` [integrations/store.py:37-42]().
3. **Remote Vaults / Account Integrations**: Tenant secrets manager blobs or signed-in account webapp vaults fetched via harness adapters [integrations/harness_adapters.py:21-46]().

### Integration Discovery Pipeline

The discovery and normalization pipeline is coordinated through the `integrations.catalog` facade [integrations/catalog.py:1-41]() backed by `integrations/_catalog_impl.py` [integrations/_catalog_impl.py:1-10]():
- `load_env_integrations()`: Scans environment variables for known vendor prefix patterns and constructs raw integration records [integrations/catalog.py:47-50]().
- `load_integrations()`: Reads persisted records from the local JSON store [integrations/store.py:37-45]().
- `merge_local_integrations()`: Combines store-based and environment-based records, enforcing environment override rules [integrations/catalog.py:52-60]().
- `classify_integrations()`: Normalizes raw dictionaries into validated typed configuration models [integrations/catalog.py:42-45]().
- `resolve_effective_integrations()`: Produces the final effective mapping of service identifiers to active configuration instances [integrations/catalog.py:73-87]().

```mermaid
graph TD
  subgraph "Input Sources"
    ENV["os.environ / .env"]
    STORE["~/.opensre/integrations.json"]
    VAULT["Webapp Vault / Account Integrations"]
  end

  subgraph "Resolution Pipeline (integrations/catalog.py)"
    ENV_LOAD["load_env_integrations"]
    STORE_LOAD["load_integrations"]
    MERGE["merge_local_integrations"]
    CLASSIFY["classify_integrations"]
    EFFECTIVE["resolve_effective_integrations"]
  end

  subgraph "Validated Models"
    MODELS["StrictConfigModel Instances"]
  end

  ENV --> ENV_LOAD
  STORE --> STORE_LOAD
  VAULT --> MERGE
  ENV_LOAD --> MERGE
  STORE_LOAD --> MERGE
  MERGE --> CLASSIFY
  CLASSIFY --> MODELS
  MODELS --> EFFECTIVE
```

**Sources:**
[integrations/catalog.py:30-87](), [integrations/store.py:37-45](), [integrations/harness_adapters.py:21-46]()

---

## The Integration Registry (`IntegrationSpec`) & Setup Specs

OpenSRE maintains a central registry of supported integration services defined via `IntegrationSpec` instances in `integrations/registry.py` [integrations/registry.py:10-27]().

### Key `IntegrationSpec` Fields
- `service`: Canonical service identifier (e.g., `"grafana"`, `"datadog"`).
- `aliases`: Alternate names or legacy keys recognized during resolution [integrations/registry.py:15]().
- `family_members`: Sub-variations or local instance families [integrations/registry.py:16]().
- `classifier`: Reference to the service classification function [integrations/registry.py:17]().
- `has_verifier`: Boolean flag indicating whether the integration provides a connection verifier [integrations/registry.py:20]().
- `direct_effective`: Determines if the service is included directly in effective tool availability maps [integrations/registry.py:21]().
- `setup_order` / `verify_order`: Integers establishing sequence positioning in CLI setup and verification loops [integrations/registry.py:24-25]().

### Setup Specs & CLI Flow
Setup specifications (`IntegrationSetupSpec` in `integrations/setup_flow.py`) define interactive prompts, field validation, and persistence hooks used by `opensre integrations setup <service>` [tests/integrations/test_cli_spec_setup.py:1-19](). Completed setup flows write credentials atomically to both the local credential store and the `.env` file, ensuring deploy preflights and runtime loaders agree on configuration state [tests/integrations/test_setup_spec_env_round_trip.py:1-16]().

```mermaid
graph TD
  CLI["opensre integrations setup service"]
  SPEC["IntegrationSetupSpec (setup_flow.py)"]
  PROMPT["Interactive Prompts & Validators"]
  STORE_WRITER["upsert_integration (store.py)"]
  ENV_SYNC["sync_env_values / sync_env_secret"]
  VERIFY["cmd_verify"]

  CLI --> SPEC
  SPEC --> PROMPT
  PROMPT --> STORE_WRITER
  PROMPT --> ENV_SYNC
  STORE_WRITER --> VERIFY
  ENV_SYNC --> VERIFY
```

**Sources:**
[integrations/registry.py:10-27](), [tests/integrations/test_cli_spec_setup.py:1-19](), [tests/integrations/test_setup_spec_env_round_trip.py:1-16]()

---

## Config Models & Multi-Instance Support

OpenSRE models integration configurations using Pydantic-based strict models (`StrictConfigModel` in `integrations/config_models.py`) and effective models (`integrations/effective_models.py`).

### Multi-Instance Configuration
Services that support multiple named connections (such as multiple Prometheus endpoints, Datadog organizations, or Kubernetes clusters) utilize instance arrays or instance name-mapping dictionaries. The classification layer parses these instances via `_classify_service_instance` in `integrations/_catalog_impl.py`, ensuring each named instance validates independently against its schema.

```mermaid
graph LR
  subgraph "Code Entity Space"
    SCM["StrictConfigModel (integrations/config_models.py)"]
    EM["effective_models.py"]
    CI["_classify_service_instance (_catalog_impl.py)"]
    RE["resolve_effective_integrations (catalog.py)"]
  end

  subgraph "Natural Language Space"
    S["Multi-Instance Service Config"]
    V["Strict Validation"]
    M["Merged Effective Mapping"]
  end

  S --> CI
  CI --> SCM
  SCM --> V
  V --> EM
  EM --> RE
  RE --> M
```

**Sources:**
[integrations/config_models.py](), [integrations/effective_models.py](), [integrations/_catalog_impl.py](), [tests/integrations/test_catalog_multi_instance.py]()

---

## Local Store & Harness Adapters

Persisted integration records are managed by `integrations/store.py`, which handles reading, writing, and locking of `~/.opensre/integrations.json`. 

To maintain clean architecture boundaries where core runtime packages (`core/agent_harness`) never directly import vendor integrations or tools, OpenSRE registers integration resolution hooks through `integrations/harness_adapters.py` into `infrastructure.harness_providers` [integrations/harness_adapters.py:1-9]().

### Harness Adapters Wiring
`register_harness_adapters()` wires functions such as `load_integrations`, `classify_integrations`, `merge_local_integrations`, and service-specific connection predicates (e.g., `_github_rest_token_resolves`, `_slack_connection_resolves`) into the central provider registry at process boot [integrations/harness_adapters.py:48-92]().

```mermaid
graph TD
  subgraph "Code Entity Space (integrations/harness_adapters.py)"
    BOOT["register_harness_adapters()"]
    STORE_FN["load_integrations (store.py)"]
    CATALOG_FN["classify_integrations & merge_local_integrations"]
    PRED_FN["_github_rest_token_resolves / _slack_connection_resolves"]
  end

  subgraph "Natural Language Space"
    HP["infrastructure/harness_providers"]
    AH["Agent Harness Runtime"]
  end

  BOOT --> HP
  STORE_FN --> HP
  CATALOG_FN --> HP
  PRED_FN --> HP
  HP --> AH
```

**Sources:**
[integrations/harness_adapters.py:1-92](), [integrations/store.py](), [infrastructure/harness_providers/__init__.py:1-110]()

---

## Error Handling, Resilience & Sentry Integration

Integration classification and environment loading incorporate robust error boundary handling to prevent malformed configurations from crashing agent processes.

- **`report_classify_failure`**: Centrally wraps classification exceptions (such as `pydantic.ValidationError`), attaching vendor tags and record IDs before reporting them to Sentry [tests/integrations/test_catalog_silent_fallback_elimination.py:51-69]().
- **`_report_env_loader_failure`**: Captures and reports environment scanning exceptions under event tags (`event=env_loader_failed`), allowing the catalog to safely skip invalid entries while maintaining operational continuity [tests/integrations/test_catalog_silent_fallback_elimination.py:72-85]().

**Sources:**
[tests/integrations/test_catalog_silent_fallback_elimination.py:1-85](), [integrations/_validation_helpers.py]()

---

# Page: Onboarding Wizard & Credential Management

# Onboarding Wizard & Credential Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/account_credits.py](config/account_credits.py)
- [config/constants/coding_agent.py](config/constants/coding_agent.py)
- [config/constants/secrets.py](config/constants/secrets.py)
- [config/constants/telegram.py](config/constants/telegram.py)
- [config/env_assignment.py](config/env_assignment.py)
- [config/env_file.py](config/env_file.py)
- [config/secrets/backend.py](config/secrets/backend.py)
- [config/secrets/local_file.py](config/secrets/local_file.py)
- [config/secrets/store.py](config/secrets/store.py)
- [infrastructure/analytics/usage_context.py](infrastructure/analytics/usage_context.py)
- [integrations/coding_agent/codex_backend.py](integrations/coding_agent/codex_backend.py)
- [integrations/coding_agent/codex_home.py](integrations/coding_agent/codex_home.py)
- [integrations/setup_flow.py](integrations/setup_flow.py)
- [integrations/telegram/chat_lookup.py](integrations/telegram/chat_lookup.py)
- [integrations/telegram/setup.py](integrations/telegram/setup.py)
- [surfaces/cli/wizard/_integration_configurators.py](surfaces/cli/wizard/_integration_configurators.py)
- [surfaces/cli/wizard/configurators/chat_notifications.py](surfaces/cli/wizard/configurators/chat_notifications.py)
- [surfaces/cli/wizard/flow.py](surfaces/cli/wizard/flow.py)
- [surfaces/cli/wizard/integration_health.py](surfaces/cli/wizard/integration_health.py)
- [surfaces/cli/wizard/integration_validators/http_probe_validators.py](surfaces/cli/wizard/integration_validators/http_probe_validators.py)
- [surfaces/cli/wizard/llm_credential.py](surfaces/cli/wizard/llm_credential.py)
- [surfaces/cli/wizard/onboard_integrations.py](surfaces/cli/wizard/onboard_integrations.py)
- [surfaces/interactive_shell/runtime/background/workers.py](surfaces/interactive_shell/runtime/background/workers.py)
- [surfaces/interactive_shell/runtime/startup/deferred_work.py](surfaces/interactive_shell/runtime/startup/deferred_work.py)
- [surfaces/interactive_shell/runtime/startup/initial_input.py](surfaces/interactive_shell/runtime/startup/initial_input.py)
- [surfaces/interactive_shell/runtime/startup/tool_registry_prewarm.py](surfaces/interactive_shell/runtime/startup/tool_registry_prewarm.py)
- [surfaces/interactive_shell/runtime/turn_host.py](surfaces/interactive_shell/runtime/turn_host.py)
- [tests/analytics/test_cli_session_identity.py](tests/analytics/test_cli_session_identity.py)
- [tests/analytics/test_usage_context.py](tests/analytics/test_usage_context.py)
- [tests/cli/wizard/test_configurators_chat_notifications.py](tests/cli/wizard/test_configurators_chat_notifications.py)
- [tests/cli/wizard/test_flow.py](tests/cli/wizard/test_flow.py)
- [tests/cli/wizard/test_integration_configurators.py](tests/cli/wizard/test_integration_configurators.py)
- [tests/cli/wizard/test_integration_health.py](tests/cli/wizard/test_integration_health.py)
- [tests/config/test_auth_enums.py](tests/config/test_auth_enums.py)
- [tests/config/test_env_assignment.py](tests/config/test_env_assignment.py)
- [tests/config/test_secret_store.py](tests/config/test_secret_store.py)
- [tests/integrations/telegram/test_cli_setup_characterization.py](tests/integrations/telegram/test_cli_setup_characterization.py)
- [tests/integrations/test_coding_agent.py](tests/integrations/test_coding_agent.py)
- [tests/integrations/test_setup_flow.py](tests/integrations/test_setup_flow.py)
- [tests/interactive_shell/runtime/test_deferred_startup_work.py](tests/interactive_shell/runtime/test_deferred_startup_work.py)
- [tests/interactive_shell/runtime/test_spinner_ticker.py](tests/interactive_shell/runtime/test_spinner_ticker.py)
- [tests/shared/llm_setup/test_env_sync.py](tests/shared/llm_setup/test_env_sync.py)
- [tests/shared/test_account_credits.py](tests/shared/test_account_credits.py)

</details>



The OpenSRE onboarding subsystem (`surfaces/cli/wizard`) provides an interactive command-line interface (`opensre onboard`) that guides users through initial LLM provider setup, API key collection, model selection, per-category configurators, and integration health validation. This page details the implementation of the wizard flow, secure credential storage backends, environment synchronization, and account authentication and credits tracking.

---

## 1. Interactive Onboarding Wizard Implementation

The wizard's entry point is `run_wizard()` located in `surfaces/cli/wizard/flow.py` [surfaces/cli/wizard/flow.py:92](). It orchestrates prompts using `questionary`, collects user selections, validates credentials, and coordinates file persistence.

### Flow Architecture and Steps
- **Mode Selection**: Establishes the wizard mode (e.g., quickstart or full integration setup) and records it to the local store [surfaces/cli/wizard/flow.py:93]().
- **Provider Catalog Resolution**: The user selects from a focused or expanded catalog defined in `surfaces/shared/llm_setup/catalog.py` via `_choose_onboarding_provider()` [surfaces/cli/wizard/flow.py:138]().
- **Credential Gathering & Validation**: Prompts for credentials or CLI binaries, invoking `_prompt_validated_llm_credential()` and validating connectivity through provider adapters [surfaces/cli/wizard/llm_credential.py:58]().
- **Keyring Recovery**: When secure storage is unavailable, instructions for configuring system keyrings are surfaced [tests/cli/wizard/test_flow.py:175-181]().

### Natural Language Space to Code Entity Space: Onboarding Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Run opensre onboard"]
        N2["Select LLM Provider"]
        N3["Input API Key / Token"]
        N4["Validate Connection"]
    end

    subgraph "Code Entity Space"
        C1["run_wizard() in surfaces/cli/wizard/flow.py"]
        C2["_choose_onboarding_provider() in surfaces/cli/wizard/flow.py"]
        C3["_prompt_validated_llm_credential() in surfaces/cli/wizard/llm_credential.py"]
        C4["validate_provider_credentials() in surfaces/cli/wizard/llm_credential.py"]
    end

    N1 -- "invokes" --> C1
    N2 -- "calls" --> C2
    N3 -- "captured by" --> C3
    N4 -- "verified by" --> C4
```
Sources: [surfaces/cli/wizard/flow.py:92](), [surfaces/cli/wizard/flow.py:138](), [surfaces/cli/wizard/llm_credential.py:58]().

---

## 2. LLM Credential Setup & Model Selection

LLM provider setup handles both API key providers and local/CLI-wrapped agent binaries (e.g., Claude Code, Codex, Cursor).

- **Catalog Integration**: `PROVIDER_BY_VALUE` indexes options from `surfaces/shared/llm_setup/catalog.py` [surfaces/cli/wizard/flow.py:148]().
- **Credential States**: `llm_credential.py` tracks outcomes such as `OK`, `CANCEL`, `DEFERRED`, `REPICK`, `UNSAVED`, and `UNVERIFIED` using the `CredentialState` enum [surfaces/cli/wizard/llm_credential.py:48-55]().
- **Model Selection**: Functions like `choose_provider_model` in `surfaces/cli/wizard/azure_openai.py` and model prompt helpers resolve standard and reasoning models per provider [surfaces/cli/wizard/flow.py:23]().

Sources: [surfaces/cli/wizard/flow.py:138](), [surfaces/cli/wizard/llm_credential.py:48-56](), [surfaces/shared/llm_setup/catalog.py:68-71]().

---

## 3. Per-Category Configurators & Integration Validators

Integration verification uses specialized functions in `surfaces/cli/wizard/integration_health.py` and underlying validators [surfaces/cli/wizard/integration_health.py:12-20](). HTTP probes verify webhook connectivity and API availability without posting live payloads [tests/cli/wizard/test_integration_health.py:96-100]().

| Integration Category | Primary Validator / Function | Scope & Verification Checks |
|----------------------|------------------------------|-----------------------------|
| Observability        | `validate_grafana_integration` | Endpoint connectivity and datasource UID discovery [tests/cli/wizard/test_integration_health.py:60-71]() |
| Cloud Infrastructure | `validate_aws_integration` | Static credential verification or IAM role check [tests/cli/wizard/test_integration_health.py:13]() |
| Development & MCP    | `validate_github_mcp_integration` | MCP endpoint health, repository scopes, and token validity [tests/cli/wizard/test_integration_health.py:16]() |
| Incident & ITSM      | `validate_servicenow_integration` | HTTP GET probes against `sys_user` table access and authentication [tests/cli/wizard/test_integration_health.py:138-147]() |
| Notifications        | `validate_slack_webhook` | Non-posting HTTP probe returning allowed HTTP statuses [tests/cli/wizard/test_integration_health.py:85-100]() |

Sources: [surfaces/cli/wizard/integration_health.py:12-20](), [tests/cli/wizard/test_integration_health.py:13-147]().

---

## 4. Secrets Store Backends & Credential Storage Tiers

OpenSRE divides persistent data into structured tiers based on sensitivity [config/env_file.py:3-12]().

- **Sensitive Key Detection**: `is_sensitive_env_key(key)` identifies tokens, passwords, private keys, and connection strings [config/env_key_sensitivity.py:32]() (tested via [tests/shared/llm_setup/test_env_sync.py:51]()).
- **Secure Storage (`~/.opensre/credentials.json`)**: Managed by `config/secrets/local_file.py` and `config/secrets/store.py` [config/secrets/store.py](). Files are written with owner-only POSIX permissions (`0o600`) [config/secrets/local_file.py]() to ensure external users cannot read them [tests/config/test_secret_store.py:135-142]().
- **Backend Availability & Errors**: `KeyringUnavailableError` tracks failures with reasons defined in `KeyringUnavailableReason` (`disabled`, `no_backend`, `backend_error`) [tests/config/test_secret_store.py:53-66]().

Sources: [config/env_file.py:3-12](), [config/secrets/store.py](), [tests/config/test_secret_store.py:53-142]().

---

## 5. Environment File Synchronization (`env_sync.py`)

The `surfaces/shared/llm_setup/env_sync.py` and `config/env_file.py` modules keep runtime environment variables, project `.env` files, and local JSON config stores synchronized [surfaces/shared/llm_setup/env_sync.py:12-13](), [config/env_file.py:150-166]().

- **`sync_provider_env`**: Updates provider selection, reasoning/chat models, and env targets without overwriting unrelated project variables [surfaces/shared/llm_setup/env_sync.py:93-97]().
- **`sync_env_secret`**: Enforces secure storage for sensitive items, throwing a `RuntimeError` if persistence fails rather than silently degrading to plain text [config/env_file.py:134-148]().
- **`clear_env_value`**: Removes stale provider keys during reconfiguration to avoid conflicting environment variables [config/env_file.py:129-131]().

### Natural Language Space to Code Entity Space: Credential Resolution & Sync Flow

```mermaid
graph TD
    subgraph "Configuration Space"
        S1["Environment Variables"]
        S2["credentials.json Store"]
        S3["Project .env File"]
    end

    subgraph "Code Entity Space"
        C1["lookup() in config/secrets/store.py"]
        C2["sync_env_values() in config/env_file.py"]
        C3["sync_provider_env() in surfaces/shared/llm_setup/env_sync.py"]
    end

    S1 -- "checked first by" --> C1
    S2 -- "fallback tier via" --> C1
    S3 -- "updated by" --> C2
    C3 -- "invokes" --> C2
```
Sources: [config/secrets/store.py](), [config/env_file.py:150-166](), [surfaces/shared/llm_setup/env_sync.py:12-13]().

---

## 6. Account Auth & Credits

Account authentication and credit tracking are managed through `config/account_credits.py`. 

- **Credit Metering**: Tracks API quotas, model execution allowances, and hosted gateway admissions.
- **Admission Gates**: Integrates with shell startup and gateway turn execution to prevent request fulfillment when account balances are exhausted.

Sources: [config/account_credits.py]()

---

# Page: Verification, Health & Delivery Adapters

# Verification, Health & Delivery Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/slack.py](config/constants/slack.py)
- [gateway/transports/slack/transport/socket_mode/heartbeat.py](gateway/transports/slack/transport/socket_mode/heartbeat.py)
- [infrastructure/scheduling/scheduler/credentials.py](infrastructure/scheduling/scheduler/credentials.py)
- [integrations/_table_render.py](integrations/_table_render.py)
- [integrations/buzz/credentials.py](integrations/buzz/credentials.py)
- [integrations/daily_update.py](integrations/daily_update.py)
- [integrations/discord/delivery.py](integrations/discord/delivery.py)
- [integrations/grafana/__init__.py](integrations/grafana/__init__.py)
- [integrations/grafana/verifier.py](integrations/grafana/verifier.py)
- [integrations/prefect/client.py](integrations/prefect/client.py)
- [integrations/probes.py](integrations/probes.py)
- [integrations/rocketchat/alarms.py](integrations/rocketchat/alarms.py)
- [integrations/rocketchat/credentials.py](integrations/rocketchat/credentials.py)
- [integrations/slack/delivery.py](integrations/slack/delivery.py)
- [integrations/telegram/alarms.py](integrations/telegram/alarms.py)
- [integrations/telegram/credentials.py](integrations/telegram/credentials.py)
- [integrations/telegram/delivery.py](integrations/telegram/delivery.py)
- [integrations/twilio/delivery.py](integrations/twilio/delivery.py)
- [integrations/verify.py](integrations/verify.py)
- [integrations/whatsapp/delivery.py](integrations/whatsapp/delivery.py)
- [surfaces/shared/terminal/health/__init__.py](surfaces/shared/terminal/health/__init__.py)
- [tests/cli/test_health_view.py](tests/cli/test_health_view.py)
- [tests/integrations/test_probe_status_enums.py](tests/integrations/test_probe_status_enums.py)
- [tests/integrations/test_rocketchat_alarms.py](tests/integrations/test_rocketchat_alarms.py)
- [tests/integrations/test_verify.py](tests/integrations/test_verify.py)
- [tests/scheduler/test_credentials.py](tests/scheduler/test_credentials.py)
- [tests/tools/interactive_shell/test_opensre_cli_plan.py](tests/tools/interactive_shell/test_opensre_cli_plan.py)
- [tests/utils/test_delivery_errors.py](tests/utils/test_delivery_errors.py)
- [tests/utils/test_delivery_transport.py](tests/utils/test_delivery_transport.py)
- [tests/utils/test_discord_delivery.py](tests/utils/test_discord_delivery.py)
- [tests/utils/test_slack_delivery.py](tests/utils/test_slack_delivery.py)
- [tests/utils/test_telegram_delivery.py](tests/utils/test_telegram_delivery.py)
- [tests/utils/test_twilio_delivery.py](tests/utils/test_twilio_delivery.py)
- [tests/utils/test_whatsapp_delivery.py](tests/utils/test_whatsapp_delivery.py)

</details>



## Purpose and Scope
This page details the verification registry, diagnostic probes, health reporting tables, doctor checks, and outbound delivery adapters used across OpenSRE integrations. These subsystems ensure that configured vendor integrations (such as Grafana, Datadog, GitHub, Slack, and Telegram) are reachable, authenticated, and correctly provisioned before agents execute diagnostic or remediation turns. Furthermore, outbound delivery adapters standardize notification dispatches across chat platforms.

Sources: `[integrations/verify.py:1-48](), [integrations/telegram/delivery.py:1-25]()`

---

## 1. Verifier Registry & Integration Verification
The verification subsystem validates credentials and endpoints for dozens of third-party services. The entry point for running checks is `verify_integrations` in `[integrations/verify.py:144-171]()`, which orchestrates verification across one or all supported services.

### Architecture & Parallel Execution
Verifiers perform blocking network I/O against vendor endpoints. To prevent latency accumulation when validating dozens of integrations, `verify_integrations` uses a `ThreadPoolExecutor` constrained by `_MAX_PARALLEL_VERIFIERS = 16` `[integrations/verify.py:46-48, 162-170]()`.

Before execution, `register_all_verifiers()` from `[integrations/_verifiers_loader.py]` is invoked to populate the verifier plugin registry via `@register_verifier` decorators `[integrations/verify.py:4-8, 30]`. 

```mermaid
graph TD
    A["User CLI Command"] --> B["verify_integrations(service)"]
    B --> C["resolve_effective_integrations()"]
    C --> D["ThreadPoolExecutor map over services"]
    D --> E["_verify_one(current_service)"]
    E --> F["get_verifier(current_service)"]
    F --> G["VerifierFn(source, config)"]
    G --> H["ProbeResult dict"]

    sub-system: "Code Entity Space"
    B -.-> B_CODE["integrations/verify.py:verify_integrations"]
    C -.-> C_CODE["integrations/verify.py:resolve_effective_integrations"]
    F -.-> F_CODE["integrations/verification.py:get_verifier"]
    G -.-> G_CODE["integrations/grafana/verifier.py:verify_grafana"]
```
*Diagram 1: Natural Language to Code Entity Space mapping for the integration verification pipeline.*

Sources: `[integrations/verify.py:1-171](), [integrations/verification.py:1-43]()`

---

## 2. Probes, Health Tables & Doctor Checks
Verification outputs are structured around the `ProbeStatus` enumeration (`[integrations/probes.py]()`), categorizing check states into `PASSED`, `FAILED`, and `MISSING`.

### Health Report Rendering
The terminal presentation layer transforms probe output dictionaries into structured, theme-compliant Rich tables using `render_health_report` and `render_health_json` (`[surfaces/shared/terminal/health/__init__.py]()`). Long detail strings (such as connection timeout tracebacks from `[integrations/grafana/verifier.py:38-43]()`) are automatically wrapped and folded within dedicated columns to avoid breaking row alignment across 80-column terminals (`[tests/cli/test_health_view.py:134-169]()`).

```mermaid
graph TD
    A["Raw Probe Results List"] --> B["_summary_counts(results)"]
    B --> C["status_badge(status)"]
    C --> D["render_health_report(console, results)"]
    D --> E["Rich Table with Folded Clauses"]

    sub-system: "Code Entity Space"
    B -.-> B_CODE["surfaces/shared/terminal/health/__init__.py:_summary_counts"]
    C -.-> C_CODE["surfaces/shared/terminal/health/__init__.py:status_badge"]
    D -.-> D_CODE["surfaces/shared/terminal/health/__init__.py:render_health_report"]
```
*Diagram 2: Code Entity mapping for terminal health report generation and badge status formatting.*

Sources: `[integrations/probes.py:1-20](), [surfaces/shared/terminal/health/__init__.py:1-120](), [tests/cli/test_health_view.py:1-170]()`

---

## 3. Outbound Delivery Adapters
OpenSRE includes outbound delivery adapters for chat platforms and notification targets, including Slack, Telegram, Discord, RocketChat, WhatsApp, Twilio, and SMTP. These modules abstract vendor-specific API structures over a shared transport layer (`[infrastructure/delivery/notifications/delivery_transport.py]()`).

### Slack Delivery Adapter
Slack notifications are posted via incoming webhooks or bot APIs (`[integrations/slack/delivery.py:37-65]()`). The helper `_post_via_incoming_webhook` formats payloads, injects Block Kit blocks (`[integrations/slack/delivery.py:75-93]()`), and sanitizes webhooks using `redaction.redact_token` (`[infrastructure/delivery/notifications/redaction.py]()`).

### Telegram Delivery Adapter
Telegram messages are delivered via `post_telegram_message` (`[integrations/telegram/delivery.py:132-174]()`), interacting with the Bot API endpoint `https://api.telegram.org/bot{bot_token}/sendMessage`. The adapter includes HTML markup tag balancing (`_balance_telegram_markup_tags`) and message truncation (`truncate_for_telegram_html`) to ensure long incident reports do not exceed `MAX_MESSAGE_SIZE` or break nested formatting tags (`[integrations/telegram/delivery.py:62-101]()`).

Sources: `[integrations/slack/delivery.py:1-93](), [integrations/telegram/delivery.py:1-185](), [config/constants/slack.py:1-65]()`

---

# Page: MCP Bridges & LLM CLI Adapters

# MCP Bridges & LLM CLI Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/tool_framework/utils/mcp_bridge.py](core/tool_framework/utils/mcp_bridge.py)
- [core/tool_framework/utils/mcp_params.py](core/tool_framework/utils/mcp_params.py)
- [integrations/github/mcp.py](integrations/github/mcp.py)
- [integrations/groundcover/client.py](integrations/groundcover/client.py)
- [integrations/llm_cli/antigravity_cli.py](integrations/llm_cli/antigravity_cli.py)
- [integrations/llm_cli/claude_code.py](integrations/llm_cli/claude_code.py)
- [integrations/llm_cli/codex.py](integrations/llm_cli/codex.py)
- [integrations/llm_cli/copilot.py](integrations/llm_cli/copilot.py)
- [integrations/llm_cli/cursor.py](integrations/llm_cli/cursor.py)
- [integrations/llm_cli/gemini_cli.py](integrations/llm_cli/gemini_cli.py)
- [integrations/llm_cli/grok_cli.py](integrations/llm_cli/grok_cli.py)
- [integrations/llm_cli/kimi.py](integrations/llm_cli/kimi.py)
- [integrations/llm_cli/opencode.py](integrations/llm_cli/opencode.py)
- [integrations/llm_cli/output.py](integrations/llm_cli/output.py)
- [integrations/llm_cli/pi_cli.py](integrations/llm_cli/pi_cli.py)
- [integrations/mcp_streamable_http_compat.py](integrations/mcp_streamable_http_compat.py)
- [integrations/mcp_transport.py](integrations/mcp_transport.py)
- [integrations/posthog_mcp/__init__.py](integrations/posthog_mcp/__init__.py)
- [integrations/posthog_mcp/tools/posthog_mcp_tool/__init__.py](integrations/posthog_mcp/tools/posthog_mcp_tool/__init__.py)
- [integrations/sentry_mcp/__init__.py](integrations/sentry_mcp/__init__.py)
- [integrations/sentry_mcp/tools/sentry_mcp_tool/__init__.py](integrations/sentry_mcp/tools/sentry_mcp_tool/__init__.py)
- [integrations/x_mcp/__init__.py](integrations/x_mcp/__init__.py)
- [integrations/x_mcp/tools/x_mcp_tool/__init__.py](integrations/x_mcp/tools/x_mcp_tool/__init__.py)
- [tests/integrations/groundcover/test_client.py](tests/integrations/groundcover/test_client.py)
- [tests/integrations/llm_cli/test_codex_adapter.py](tests/integrations/llm_cli/test_codex_adapter.py)
- [tests/integrations/test_github_mcp_validation.py](tests/integrations/test_github_mcp_validation.py)
- [tests/integrations/test_mcp_transport.py](tests/integrations/test_mcp_transport.py)
- [tests/integrations/test_posthog_mcp.py](tests/integrations/test_posthog_mcp.py)
- [tests/integrations/test_x_mcp.py](tests/integrations/test_x_mcp.py)
- [tests/tools/test_mcp_bridge.py](tests/tools/test_mcp_bridge.py)
- [tests/tools/test_mcp_params.py](tests/tools/test_mcp_params.py)
- [tests/tools/test_mcp_tool_listing.py](tests/tools/test_mcp_tool_listing.py)
- [tests/tools/test_posthog_mcp_tool.py](tests/tools/test_posthog_mcp_tool.py)
- [tests/tools/test_sentry_mcp_tool.py](tests/tools/test_sentry_mcp_tool.py)

</details>



This page details the Model Context Protocol (MCP) transport utilities, vendor-specific MCP bridges (GitHub, PostHog, Sentry, X, Pipedream/Groundcover), and the `integrations/llm_cli/` adapters that enable OpenSRE to drive external LLM CLIs (Codex, Claude Code, Cursor, Copilot, Gemini, Antigravity, OpenCode, Kimi, Grok, and Pi).

---

## 1. MCP Transport & Bridge Architecture

OpenSRE provides a unified client foundation for MCP servers supporting `streamable-http`, Server-Sent Events (`sse`), and `stdio` transports [integrations/posthog_mcp/__init__.py:14-22](), [integrations/sentry_mcp/__init__.py:14-22](), [integrations/x_mcp/__init__.py:13-28](). 

The core transport layers reside in `integrations/mcp_transport.py` and `integrations/mcp_client.py`, with HTTP-compat streaming wrappers in `integrations/mcp_streamable_http_compat.py`. Bridge utilities in `core/tool_framework/utils/mcp_bridge.py` and `core/tool_framework/utils/mcp_params.py` abstract tool listing and execution so that models can interact with generic MCP endpoints via bounded listings and parameter injection.

### Diagram: MCP Bridge Execution Flow (Natural Language to Code Entity Space)

```mermaid
graph TD
    UserQuery[""Natural Language Investigation Query""] --> AgentHarness[""Agent Harness core/tool_framework""]
    AgentHarness --> ListTool[""list_posthog_tools integrations/posthog_mcp/tools/posthog_mcp_tool/__init__.py""]
    AgentHarness --> CallTool[""call_posthog_tool integrations/posthog_mcp/tools/posthog_mcp_tool/__init__.py""]
    CallTool --> ResolveCfg[""PostHogMCPConfig integrations/posthog_mcp/__init__.py""]
    ResolveCfg --> StreamClient[""streamable_http_client integrations/mcp_streamable_http_compat.py""]
    StreamClient --> ClientSess[""ClientSession mcp.client.session""]
    ClientSess --> RemoteServer[""Hosted MCP Server JSON-RPC endpoint""]
```
*Sources: `integrations/posthog_mcp/__init__.py:91-178` [integrations/posthog_mcp/__init__.py:91-178](), `integrations/posthog_mcp/tools/posthog_mcp_tool/__init__.py:63-108` [integrations/posthog_mcp/tools/posthog_mcp_tool/__init__.py:63-108]()*

---

## 2. Vendor-Specific MCP Implementations

### GitHub MCP & OAuth
The GitHub integration (`integrations/github/mcp.py`) standardizes connection config via `GitHubMCPConfig` [integrations/github/mcp.py:138-152](). It supports OAuth tokens, personal access tokens, and the hosted Copilot MCP endpoint (`api.githubcopilot.com`) [integrations/github/mcp.py:40-91](). It handles path-based tool surface negotiation (`/mcp/x/all/readonly`) [integrations/github/mcp.py:115-136]() and repository probe validation [tests/integrations/test_github_mcp_validation.py:104-162]().

### PostHog MCP
Configured via `PostHogMCPConfig` [integrations/posthog_mcp/__init__.py:91-106](), PostHog MCP exposes product analytics, error tracking, feature flags, and HogQL querying [integrations/posthog_mcp/__init__.py:1-12](). The tool wrapper (`call_posthog_tool` and `list_posthog_tools`) injects verified connection parameters (`posthog_url`, `posthog_token`, etc.) so the LLM cannot hallucinate transport settings [tests/tools/test_posthog_mcp_tool.py:41-58](). It includes smart rewriting heuristics (`_rewrite_posthog_exec_call`) to correct botched `exec` shapes or raw SQL inputs [integrations/posthog_mcp/tools/posthog_mcp_tool/__init__.py:139-176]().

### Sentry MCP
Defined in `integrations/sentry_mcp/` (`SentryMCPConfig` [integrations/sentry_mcp/__init__.py:86-101]()), Sentry MCP exposes issues, events, traces, replays, and Seer root-cause analysis tools [integrations/sentry_mcp/__init__.py:1-12](). Tool listings are bounded to protect the agent's context budget [integrations/sentry_mcp/tools/sentry_mcp_tool/__init__.py:113-171]().

### X (Twitter) MCP & Groundcover
* **X MCP** (`integrations/x_mcp/`): Implements `XMCPConfig` [integrations/x_mcp/__init__.py:88-100]() supporting `streamable-http`, `sse`, and local `stdio` process execution with environment variable forwarding (`X_BEARER_TOKEN`) [integrations/x_mcp/__init__.py:13-28]().
* **Groundcover** (`integrations/groundcover/client.py`): A read-only client `GroundcoverClient` targeting groundcover's public streamable-HTTP MCP endpoint for gcQL queries and topology inspections [integrations/groundcover/client.py:1-126]().

*Sources: `integrations/github/mcp.py:1-180` [integrations/github/mcp.py:1-180](), `integrations/posthog_mcp/__init__.py:1-186` [integrations/posthog_mcp/__init__.py:1-186](), `integrations/sentry_mcp/__init__.py:1-197` [integrations/sentry_mcp/__init__.py:1-197](), `integrations/groundcover/client.py:1-180` [integrations/groundcover/client.py:1-180]()*

---

## 3. LLM CLI Adapters Subsystem

The `integrations/llm_cli/` package houses adapters for external developer tooling CLI binaries. Each adapter implements detection (`detect()`), binary resolution, version parsing, and headless execution (`build()`) [integrations/llm_cli/codex.py:124-185](), [integrations/llm_cli/antigravity_cli.py:135-172]().

### Base Primitives & Binary Resolution
* **Binary Resolver** (`integrations/llm_cli/binary_resolver.py`): Locates CLI binaries using explicit environment overrides (e.g., `CODEX_BIN`, `ANTIGRAVITY_CLI_BIN`), `shutil.which`, and common npm/pip fallback prefix directories [tests/integrations/llm_cli/test_codex_adapter.py:13-18](), [integrations/llm_cli/codex.py:135-140]().
* **Text Flattening** (`integrations/llm_cli/text.py`): Converts multi-role message arrays into unified prompt strings (`flatten_messages_to_prompt`) suitable for non-interactive CLI arguments [tests/integrations/llm_cli/test_codex_adapter.py:33-44]().

### Supported CLI Adapters
1. **Codex** (`integrations/llm_cli/codex.py`): Invokes non-interactive `codex exec` with a read-only sandbox [integrations/llm_cli/codex.py:1-125](). Forwards OpenAI platform keys or hosted route overrides [integrations/llm_cli/codex.py:3-5,97-111]().
2. **Claude Code** (`integrations/llm_cli/claude_code.py`): Headless execution adapter for Anthropic's Claude Code CLI.
3. **Cursor** (`integrations/llm_cli/cursor.py`): Integration adapter for Cursor CLI workflows.
4. **GitHub Copilot CLI** (`integrations/llm_cli/copilot.py`): Adapter for GitHub Copilot CLI invocations.
5. **Gemini & Antigravity CLI** (`integrations/llm_cli/antigravity_cli.py`, `integrations/llm_cli/gemini_cli.py`): Google Antigravity (`agy -p`) and legacy Gemini CLI adapters managing Google Auth keyless fallback and timeout clamping [integrations/llm_cli/antigravity_cli.py:1-76]().
6. **OpenCode, Kimi, Grok & Pi** (`integrations/llm_cli/opencode.py`, `integrations/llm_cli/kimi.py`, `integrations/llm_cli/grok_cli.py`, `integrations/llm_cli/pi_cli.py`): Specialized adapters for OpenCode, Moonshot Kimi, xAI Grok, and Pi CLIs.

### Diagram: CLI Adapter Execution & Prompt Flattening (Natural Language to Code Entity Space)

```mermaid
graph TD
    AgentChat[""Agent Transcript & Messages""] --> Flatten[""flatten_messages_to_prompt integrations/llm_cli/text.py""]
    Flatten --> PromptStr[""Flattened Markdown Prompt String""]
    PromptStr --> AdapterBuild[""AntigravityCLIAdapter.build() integrations/llm_cli/antigravity_cli.py""]
    AdapterBuild --> ResolveBin[""resolve_cli_binary integrations/llm_cli/binary_resolver.py""]
    ResolveBin --> SubprocessRun[""subprocess.run agy -p""]
    SubprocessRun --> OutputParser[""require_nonempty_output integrations/llm_cli/output.py""]
```
*Sources: `integrations/llm_cli/antigravity_cli.py:37-93` [integrations/llm_cli/antigravity_cli.py:37-93](), `integrations/llm_cli/codex.py:124-185` [integrations/llm_cli/codex.py:124-185]()*

---

# Page: Interactive Shell (REPL)

# Interactiveshell (REPL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agent_harness/prompts/grounding/provider.py](core/agent_harness/prompts/grounding/provider.py)
- [core/agent_harness/spi/__init__.py](core/agent_harness/spi/__init__.py)
- [core/agent_harness/spi/accounting.py](core/agent_harness/spi/accounting.py)
- [core/agent_harness/spi/session_state.py](core/agent_harness/spi/session_state.py)
- [integrations/llm_cli/AGENTS.md](integrations/llm_cli/AGENTS.md)
- [integrations/llm_cli/env_overrides.py](integrations/llm_cli/env_overrides.py)
- [integrations/llm_cli/registry.py](integrations/llm_cli/registry.py)
- [integrations/llm_cli/subprocess_env.py](integrations/llm_cli/subprocess_env.py)
- [surfaces/interactive_shell/AGENTS.md](surfaces/interactive_shell/AGENTS.md)
- [surfaces/interactive_shell/controller.py](surfaces/interactive_shell/controller.py)
- [surfaces/interactive_shell/main.py](surfaces/interactive_shell/main.py)
- [surfaces/interactive_shell/runtime/AGENTS.md](surfaces/interactive_shell/runtime/AGENTS.md)
- [surfaces/interactive_shell/runtime/core/turn_detection.py](surfaces/interactive_shell/runtime/core/turn_detection.py)
- [surfaces/interactive_shell/session/session.py](surfaces/interactive_shell/session/session.py)
- [surfaces/interactive_shell/session/terminal_session.py](surfaces/interactive_shell/session/terminal_session.py)
- [tests/e2e/AGENTS.md](tests/e2e/AGENTS.md)
- [tests/integrations/llm_cli/test_pi_adapter.py](tests/integrations/llm_cli/test_pi_adapter.py)

</details>



## Purpose and Scope

The OpenSRE Interactive Shell (REPL) is an asynchronous, zero-exit terminal environment located under `surfaces/interactive_shell/` [surfaces/interactive_shell/AGENTS.md:1-11](). It ties together entrypoint bootstrapping (`main.py`) [surfaces/interactive_shell/main.py:1-69](), runtime orchestration (`controller.py`) [surfaces/interactive_shell/controller.py:170-185](), terminal-specific session state (`Session` and `TerminalSession`) [surfaces/interactive_shell/session/session.py:18-32](), and command registries. 

This page serves as a high-level parent overview of the interactive shell subsystem. For deep technical implementation details, refer to the child pages below:
- [Terminal UI & Rendering](#5.1)
- [Shell Runtime & Turn Execution](#5.2)
- [Slash Command Registry](#5.3)
- [Shell Sessions, Resume & Account Gate](#5.4)

---

## Big Picture: Subsystem Architecture

The interactive shell coordinates multiple decoupled subsystems—terminal UI rendering, event loop scheduling, ReAct agent harness turns, and slash command routing—while maintaining responsiveness for users investigating incidents or managing infrastructure.

```mermaid
graph TD
    EntryPoint["surfaces/interactive_shell/main.py:run_repl_async"] --> Controller["InteractiveShellController"]
    Controller --> TurnHost["surfaces/interactive_shell/runtime/turn_host.py"]
    Controller --> UI["surfaces/interactive_shell/ui/terminal_ui.py"]
    TurnHost --> ShellTurn["surfaces/interactive_shell/runtime/shell_turn_execution.py"]
    ShellTurn --> Harness["core.agent_harness.turns.orchestrator.run_turn"]
    Controller --> SlashRegistry["surfaces/interactive_shell/command_registry/"]
    Controller --> State["surfaces/interactive_shell/runtime/core/state.py:ReplState"]
```
*Sources: [surfaces/interactive_shell/main.py:61-142](), [surfaces/interactive_shell/controller.py:170-198](), [surfaces/interactive_shell/runtime/AGENTS.md:62-97]()*

---

## 5.1 Terminal UI & Rendering

The terminal presentation layer relies on `prompt_toolkit` and Rich to handle live streaming output, multi-line prompt composition (`PromptBuilder`), status spinners, transcript stores, and interactive choice menus. It abstracts theme palettes and manages scrollback safety.

For details on prompt sessions, composers, render regions, streaming buffers, action rendering, and themes, see [Terminal UI & Rendering](#5.1).

*Sources: [surfaces/interactive_shell/AGENTS.md:16-28](), [surfaces/interactive_shell/runtime/AGENTS.md:26-30]*

---

## 5.2 Shell Runtime & Turn Execution

The runtime tier coordinates background workers, asynchronous turn queues, loop scheduling, and startup sequences (including account gates and demo pickers). It binds shell-specific adapters to the core agent harness (`core.agent_harness`), executing ReAct loops while honoring cooperative cancellation and concurrency locks.

For details on turn execution flows, action turn hosts, subprocess runners, and warmup sequences, see [Shell Runtime & Turn Execution](#5.2).

*Sources: [surfaces/interactive_shell/main.py:21-34](), [surfaces/interactive_shell/controller.py:59-72](), [surfaces/interactive_shell/runtime/AGENTS.md:38-60]*

---

## 5.3 Slash Command Registry

Slash commands provide structured controls and shortcut actions within the REPL. The `SLASH_COMMANDS` registry manages dispatch, argument validation, and interactive integrations/tools browsers. It also enforces REPL-to-CLI parity via the `MCP_BY_COMMAND` catalog.

For details on exclusive-stdin menu commands, custom command handlers, and help suggestions, see [Slash Command Registry](#5.3).

*Sources: [surfaces/interactive_shell/AGENTS.md:46-105]*

---

## 5.4 Shell Sessions, Resume & Account Gate

Session management bridges persistent session state (`SessionCore` combined with `TerminalSession`) with interactive shell workflows. It handles session resumes (`/resume`, `/new`), prompt history logs, the sign-in gate, and telemetry capture (`turn_outcome_recorder`).

For details on resume scenarios, pickers, and prompt log lifecycles, see [Shell Sessions, Resume & Account Gate](#5.4).

*Sources: [surfaces/interactive_shell/session/session.py:18-54](), [surfaces/interactive_shell/session/terminal_session.py:65-106]*

---

## Natural Language to Code Entity Mapping

The following diagram bridges user intent (natural language prompts or slash commands) to concrete code entities within the interactive shell subsystem:

```mermaid
sequenceDiagram
    participant User as "User Input"
    participant Main as "surfaces/interactive_shell/main.py:run_repl_async"
    participant Ctrl as "InteractiveShellController"
    participant Host as "runtime.turn_host.run_agent_turn"
    participant Exec as "runtime.shell_turn_execution.execute_shell_turn"
    participant Harness as "core.agent_harness.turns.orchestrator.run_turn"

    User->>Main: "Investigate gateway error 500"
    Main->>Ctrl: start_interactive_shell()
    Ctrl->>Host: run_agent_turn(runtime, text)
    Host->>Exec: execute_shell_turn(runtime, text)
    Exec->>Harness: run_turn(session, text)
    Harness-->>Exec: Agent turn outcome
    Exec-->>Host: Rendered response
    Host-->>Ctrl: Turn complete
```
*Sources: [surfaces/interactive_shell/main.py:61-142](), [surfaces/interactive_shell/controller.py:170-200](), [surfaces/interactive_shell/runtime/AGENTS.md:62-97]*

---

# Page: Terminal UI & Rendering

# Terminal UI & Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/ci_fixes.py](config/constants/ci_fixes.py)
- [docs/cicd/github-ci-fix.mdx](docs/cicd/github-ci-fix.mdx)
- [gateway/tests/telegram/test_approvals.py](gateway/tests/telegram/test_approvals.py)
- [infrastructure/terminal/__init__.py](infrastructure/terminal/__init__.py)
- [infrastructure/terminal/theme.py](infrastructure/terminal/theme.py)
- [integrations/github/tools/ci_fix/ledger.py](integrations/github/tools/ci_fix/ledger.py)
- [surfaces/interactive_shell/command_registry/help.py](surfaces/interactive_shell/command_registry/help.py)
- [surfaces/interactive_shell/runtime/action_turn.py](surfaces/interactive_shell/runtime/action_turn.py)
- [surfaces/interactive_shell/runtime/agent_harness_adapters.py](surfaces/interactive_shell/runtime/agent_harness_adapters.py)
- [surfaces/interactive_shell/runtime/core/prompt_builder.py](surfaces/interactive_shell/runtime/core/prompt_builder.py)
- [surfaces/interactive_shell/runtime/core/state.py](surfaces/interactive_shell/runtime/core/state.py)
- [surfaces/interactive_shell/runtime/input_policy.py](surfaces/interactive_shell/runtime/input_policy.py)
- [surfaces/interactive_shell/runtime/shell_turn_execution.py](surfaces/interactive_shell/runtime/shell_turn_execution.py)
- [surfaces/interactive_shell/runtime/turn_seams.py](surfaces/interactive_shell/runtime/turn_seams.py)
- [surfaces/interactive_shell/ui/__init__.py](surfaces/interactive_shell/ui/__init__.py)
- [surfaces/interactive_shell/ui/ask_user.py](surfaces/interactive_shell/ui/ask_user.py)
- [surfaces/interactive_shell/ui/auto_status.py](surfaces/interactive_shell/ui/auto_status.py)
- [surfaces/interactive_shell/ui/ci_fix_status.py](surfaces/interactive_shell/ui/ci_fix_status.py)
- [surfaces/interactive_shell/ui/input_prompt/__init__.py](surfaces/interactive_shell/ui/input_prompt/__init__.py)
- [surfaces/interactive_shell/ui/input_prompt/alternate_scroll.py](surfaces/interactive_shell/ui/input_prompt/alternate_scroll.py)
- [surfaces/interactive_shell/ui/input_prompt/command_tray.py](surfaces/interactive_shell/ui/input_prompt/command_tray.py)
- [surfaces/interactive_shell/ui/input_prompt/completion.py](surfaces/interactive_shell/ui/input_prompt/completion.py)
- [surfaces/interactive_shell/ui/input_prompt/frame.py](surfaces/interactive_shell/ui/input_prompt/frame.py)
- [surfaces/interactive_shell/ui/input_prompt/key_bindings.py](surfaces/interactive_shell/ui/input_prompt/key_bindings.py)
- [surfaces/interactive_shell/ui/input_prompt/rendering.py](surfaces/interactive_shell/ui/input_prompt/rendering.py)
- [surfaces/interactive_shell/ui/input_prompt/session.py](surfaces/interactive_shell/ui/input_prompt/session.py)
- [surfaces/interactive_shell/ui/input_prompt/style.py](surfaces/interactive_shell/ui/input_prompt/style.py)
- [surfaces/interactive_shell/ui/poster.py](surfaces/interactive_shell/ui/poster.py)
- [surfaces/interactive_shell/ui/streaming/__init__.py](surfaces/interactive_shell/ui/streaming/__init__.py)
- [surfaces/interactive_shell/ui/streaming/closer.py](surfaces/interactive_shell/ui/streaming/closer.py)
- [surfaces/interactive_shell/ui/streaming/loop.py](surfaces/interactive_shell/ui/streaming/loop.py)
- [surfaces/interactive_shell/ui/streaming/renderer.py](surfaces/interactive_shell/ui/streaming/renderer.py)
- [surfaces/interactive_shell/ui/terminal_ui.py](surfaces/interactive_shell/ui/terminal_ui.py)
- [surfaces/interactive_shell/ui/transcript_view/control.py](surfaces/interactive_shell/ui/transcript_view/control.py)
- [surfaces/shared/terminal/banner/__init__.py](surfaces/shared/terminal/banner/__init__.py)
- [surfaces/shared/terminal/banner/banner.py](surfaces/shared/terminal/banner/banner.py)
- [surfaces/shared/terminal/banner/banner_state.py](surfaces/shared/terminal/banner/banner_state.py)
- [surfaces/shared/terminal/components/choice_menu.py](surfaces/shared/terminal/components/choice_menu.py)
- [surfaces/shared/terminal/components/key_reader.py](surfaces/shared/terminal/components/key_reader.py)
- [tests/infrastructure/database/test_sqlite.py](tests/infrastructure/database/test_sqlite.py)
- [tests/infrastructure/terminal/test_theme.py](tests/infrastructure/terminal/test_theme.py)
- [tests/integrations/github/test_ci_fix_ledger.py](tests/integrations/github/test_ci_fix_ledger.py)
- [tests/interactive_shell/runtime/test_agent_harness_adapters.py](tests/interactive_shell/runtime/test_agent_harness_adapters.py)
- [tests/interactive_shell/runtime/test_spinner_state.py](tests/interactive_shell/runtime/test_spinner_state.py)
- [tests/interactive_shell/test_terminal_runtime.py](tests/interactive_shell/test_terminal_runtime.py)
- [tests/interactive_shell/ui/test_ask_user.py](tests/interactive_shell/ui/test_ask_user.py)
- [tests/interactive_shell/ui/test_auto_status.py](tests/interactive_shell/ui/test_auto_status.py)
- [tests/interactive_shell/ui/test_banner.py](tests/interactive_shell/ui/test_banner.py)
- [tests/interactive_shell/ui/test_banner_launch_status_imports.py](tests/interactive_shell/ui/test_banner_launch_status_imports.py)
- [tests/interactive_shell/ui/test_ci_fix_status.py](tests/interactive_shell/ui/test_ci_fix_status.py)
- [tests/interactive_shell/ui/test_command_tray.py](tests/interactive_shell/ui/test_command_tray.py)
- [tests/interactive_shell/ui/test_input_prompt.py](tests/interactive_shell/ui/test_input_prompt.py)
- [tests/interactive_shell/ui/test_prompt_stdout.py](tests/interactive_shell/ui/test_prompt_stdout.py)
- [tests/interactive_shell/ui/test_prompt_visibility.py](tests/interactive_shell/ui/test_prompt_visibility.py)
- [tests/interactive_shell/ui/test_streaming.py](tests/interactive_shell/ui/test_streaming.py)
- [tests/interactive_shell/ui/test_task_plan.py](tests/interactive_shell/ui/test_task_plan.py)
- [tests/interactive_shell/ui/test_transcript_view.py](tests/interactive_shell/ui/test_transcript_view.py)
- [tests/shared/terminal/test_choice_menu.py](tests/shared/terminal/test_choice_menu.py)
- [tests/shared/terminal/test_key_reader.py](tests/shared/terminal/test_key_reader.py)
- [tests/tools/test_registry_index.py](tests/tools/test_registry_index.py)

</details>



## Purpose & Scope
This page details the terminal user interface (UI) and rendering architecture of OpenSRE (`surfaces/interactive_shell/ui/`) [surfaces/interactive_shell/ui/__init__.py:1-25](). OpenSRE uses a hybrid rendering model combining `prompt_toolkit` for stateful prompt editing, command completion, and inline key-bindings with `rich` for high-performance streaming markdown, tables, and transcript scrollback. 

---

## Prompt Session, Composer & Completion System
The core input interface is assembled via `build_prompt_session` [surfaces/interactive_shell/ui/input_prompt/session.py:1-275](), which configures a multiline `PromptSession` equipped with persistent history [tests/interactive_shell/test_terminal_runtime.py:163-183](), lexical syntax highlighting via `ReplInputLexer`, and command completion via `ShellCompleter`.

```mermaid
graph TD
    sub5["User Input"] -->|Keystrokes| pt["prompt_toolkit PromptSession"]
    pt --> lex["ReplInputLexer"]
    pt --> cmp["ShellCompleter"]
    pt --> tr["CommandTrayControl"]
    lex -->|Highlights| frg["FormattedText"]
    cmp -->|Matches| tr
    tr -->|Renders| box["rounded_composer_frame"]

    style pt fill:#none,stroke:#000,stroke-width:2px
    style box fill:#none,stroke:#000,stroke-width:2px
```
*Diagram 1: Natural Language Space to Code Entity Space — Input Composer & Completion*

### Key Components & Data Flow
- **Composer Frame (`rounded_composer_frame`)**: Wraps the editable buffer in a visual container styled with the active theme's `INPUT_SURFACE` background [surfaces/interactive_shell/ui/input_prompt/frame.py:1-50](), ensuring the input box is visibly lifted from the terminal background.
- **Command Tray (`CommandTrayControl`)**: Appears above the input buffer when completions are active and the buffer has focus, rendering available slash commands and tool options [surfaces/interactive_shell/ui/input_prompt/command_tray.py:1-120]() [surfaces/interactive_shell/ui/input_prompt/session.py:114-124]().
- **Height Limiting (`_limit_editable_height`)**: Clamps the editable input height between `1` and `_COMPOSER_MAX_EDIT_ROWS` (8 rows) using a `Dimension` object, preventing multi-line input boxes from unbounded expansion while attaching a custom `ComposerCaret` [surfaces/interactive_shell/ui/input_prompt/session.py:44-69]().

Sources:
- `surfaces/interactive_shell/ui/input_prompt/session.py` [surfaces/interactive_shell/ui/input_prompt/session.py:1-146]()
- `tests/interactive_shell/test_terminal_runtime.py` [tests/interactive_shell/test_terminal_runtime.py:153-183]()

---

## Live Prompt Region, ReplState & SpinnerState
Dynamic status information rendered above the prompt composer is managed by `render_prompt_region` [surfaces/interactive_shell/ui/terminal_ui.py:63-206]() and driven by runtime state containers: `ReplState` and `SpinnerState` [surfaces/interactive_shell/runtime/core/state.py:74-126]().

### ReplState & Turn Phases
`ReplState` maintains single-source-of-truth variables for the active background task, cancellation tokens, user exit requests, and explicit turn phases (`TurnPhase`) [surfaces/interactive_shell/runtime/core/state.py:83-126]():
- `IDLE`: Awaiting user input.
- `DISPATCHING`: Executing agent turns or tool loops.
- `AWAITING_CONFIRMATION`: Paused at an execution gate or confirmation dialog.
- `CANCELLING`: Propagating interrupt signals (`Ctrl+C` or host cancel events).

### SpinnerState & Inline Status
`SpinnerState` coordinates animated braille spinner frames [infrastructure/terminal/spinner_frames.py:1-13](), elapsed time counters, active tool descriptions, and byte/token telemetry [surfaces/interactive_shell/runtime/core/state.py:1-205](). When a turn is busy, `inline_spinner_ansi()` formats a single-line status summary (e.g., `Thinking… 3s` or tool execution feedback) anchored against right-side escape guidance (`Esc to stop`) [tests/interactive_shell/runtime/test_spinner_state.py:11-47]().

Sources:
- `surfaces/interactive_shell/ui/terminal_ui.py` [surfaces/interactive_shell/ui/terminal_ui.py:43-157]()
- `surfaces/interactive_shell/runtime/core/state.py` [surfaces/interactive_shell/runtime/core/state.py:74-177]()
- `tests/interactive_shell/runtime/test_spinner_state.py` [tests/interactive_shell/runtime/test_spinner_state.py:11-105]()

---

## Transcript View, Scrollback & Full-Screen Architecture
When initialized as a full-screen application, OpenSRE binds a `TranscriptStore` and `TranscriptControl` to manage scrollback output independently of the terminal's native history [surfaces/interactive_shell/ui/transcript_view/control.py:1-100]().

### Transcript Data Flow
1. **Model & Tool Outputs**: Streamed chunks or block completions are written to `TranscriptStore`.
2. **Dynamic Width Reflow**: Unlike static ANSI text dumps, `TranscriptControl` re-renders stored blocks (such as user turns via `user_turn_renderable` or assistant responses) dynamically at the current terminal width during every paint cycle [tests/interactive_shell/ui/test_input_prompt.py:104-149]().
3. **Scroll Keybindings**: Key handlers (`_transcript_scroll_bindings`) permit scrolling through large turn histories without losing application context [surfaces/interactive_shell/runtime/core/prompt_builder.py:122-126]().

Sources:
- `tests/interactive_shell/ui/test_input_prompt.py` [tests/interactive_shell/ui/test_input_prompt.py:104-168]()
- `surfaces/interactive_shell/runtime/core/prompt_builder.py` [surfaces/interactive_shell/runtime/core/prompt_builder.py:62-138]()

---

## Task Plan Overlays & Interactive Widgets
OpenSRE supports rendering structured task plans (checklists) directly above the prompt region [surfaces/interactive_shell/ui/task_plan/__init__.py:1-60]().

```mermaid
graph TD
    subgraph Natural Language Space
        U["User Turn / Goal"] --> P["TaskPlan & Steps"]
        U --> G["Gateway Task Plan"]
    end

    subgraph Code Entity Space
        P --> tp["task_plan_overlay_ansi(plan)"]
        G --> gp["gateway_plan_overlay_ansi(gateway_plan)"]
        tp --> rt["render_prompt_region()"]
        gp --> rt
        rt --> st["ReplState.plan_expanded (Ctrl+P)"]
    end

    style tp fill:#none,stroke:#000,stroke-width:2px
    style gp fill:#none,stroke:#000,stroke-width:2px
    style rt fill:#none,stroke:#000,stroke-width:2px
```
*Diagram 2: Task Plan Rendering Dataflow from Runtime State to Terminal UI*

### Expansion and Interactivity
- **Checklist Overlays**: `task_plan_overlay_ansi` and `gateway_plan_overlay_ansi` render step-by-step progress tracking [surfaces/interactive_shell/ui/terminal_ui.py:98-137]().
- **Toggle Binding**: Pressing `Ctrl+P` (or `Alt+P`) triggers `install_plan_expand_key_bindings`, toggling `ReplState.plan_expanded` to expand or collapse detailed step annotations [surfaces/interactive_shell/runtime/core/prompt_builder.py:144-151]() [surfaces/interactive_shell/runtime/core/state.py:118-133]().
- **Confirmation Menus**: When `TurnPhase.AWAITING_CONFIRMATION` is active, the composer box is hidden (`typing_box_hidden`) and replaced by an arrow-navigable Yes/No selection widget driven by confirmation key-bindings [surfaces/interactive_shell/ui/terminal_ui.py:92-147]() [surfaces/interactive_shell/runtime/core/prompt_builder.py:127-143]().

Sources:
- `surfaces/interactive_shell/ui/terminal_ui.py` [surfaces/interactive_shell/ui/terminal_ui.py:92-148]()
- `surfaces/interactive_shell/runtime/core/state.py` [surfaces/interactive_shell/runtime/core/state.py:118-133]()
- `surfaces/interactive_shell/runtime/core/prompt_builder.py` [surfaces/interactive_shell/runtime/core/prompt_builder.py:91-151]()

---

## Streaming Renderer & Rich Console Integration
Real-time model responses and tool feedback are processed through the streaming renderer (`surfaces/interactive_shell/ui/streaming/`) [surfaces/interactive_shell/ui/streaming/__init__.py:1-30]().

### StreamingConsole & Rich Output
- **StreamingConsole**: Custom subclass of Rich's `Console` designed to handle live token chunks without triggering infinite recursion in status spinners [tests/interactive_shell/test_terminal_runtime.py:93-105]() [surfaces/interactive_shell/ui/streaming/console.py:1-80]().
- **Block Renderers**: Functions like `render_note_block`, `render_markdown_block`, and `publish_full_response` format assistant output with proper indentation, recessed base styling, and ANSI link normalisation [tests/interactive_shell/ui/test_streaming.py:31-74]().
- **Non-TTY Fallbacks**: When running in non-interactive pipes or CI environments, streaming helpers automatically fall back to silent drains or plain text prints [tests/interactive_shell/ui/test_streaming.py:146-189]().

Sources:
- `tests/interactive_shell/test_terminal_runtime.py` [tests/interactive_shell/test_terminal_runtime.py:93-105]()
- `tests/interactive_shell/ui/test_streaming.py` [tests/interactive_shell/ui/test_streaming.py:31-126]()

---

## Launch Banner & Color Themes
The terminal UI initialization begins with static chrome rendering and theme resolution.

### Launch Banner
Rendered via `render_launch_banner` [surfaces/shared/terminal/banner/banner.py:1-120](), the startup banner displays a borderless centered hero containing the wordmark (or braille ring logo on wide terminals), version string, and installation health metrics (such as available skills and CI fixes counts) [tests/interactive_shell/ui/test_banner.py:46-108](). On TTY terminals, it performs a brief in-place spin sequence [tests/interactive_shell/ui/test_banner.py:123-162]().

### Theme Registry (`CliTheme`)
The single source of truth for all terminal color codes is defined in `infrastructure/terminal/theme.py` [infrastructure/terminal/theme.py:1-208](). It provides `CliTheme` instances stored in `THEME_REGISTRY` covering palettes such as `green`, `blue`, `amber`, `nord`, and `mono`.
- **Semantic Tokens**: `HIGHLIGHT`, `BRAND`, `TEXT`, `SECONDARY`, `DIM`, `WARNING`, `ERROR`, `BG`, and `INPUT_SURFACE`. Direct rich named colors or raw ANSI codes outside this module are strictly forbidden [infrastructure/terminal/theme.py:1-30]().

Sources:
- `infrastructure/terminal/theme.py` [infrastructure/terminal/theme.py:42-208]()
- `tests/interactive_shell/ui/test_banner.py` [tests/interactive_shell/ui/test_banner.py:46-172]()

---

# Page: Shell Runtime & Turn Execution

# Shell Runtime & Turn Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/product.py](config/constants/product.py)
- [config/constants/secrets.py](config/constants/secrets.py)
- [config/constants/skills.py](config/constants/skills.py)
- [config/secrets/backend.py](config/secrets/backend.py)
- [config/secrets/local_file.py](config/secrets/local_file.py)
- [config/secrets/store.py](config/secrets/store.py)
- [core/agent_harness/agent_build_config.py](core/agent_harness/agent_build_config.py)
- [core/agent_harness/prompts/skills/catalog/demo_menu.py](core/agent_harness/prompts/skills/catalog/demo_menu.py)
- [core/agent_harness/prompts/skills/onboarding-github-ci/SKILL.md](core/agent_harness/prompts/skills/onboarding-github-ci/SKILL.md)
- [core/agent_harness/prompts/skills/onboarding-github-ci/d-connecting-slack/SKILL.md](core/agent_harness/prompts/skills/onboarding-github-ci/d-connecting-slack/SKILL.md)
- [core/agent_harness/runtime.py](core/agent_harness/runtime.py)
- [core/agent_harness/session/pending_choice.py](core/agent_harness/session/pending_choice.py)
- [core/agent_harness/task_plan/conclusion.py](core/agent_harness/task_plan/conclusion.py)
- [gateway/core/chat_agent_build.py](gateway/core/chat_agent_build.py)
- [gateway/tests/host/test_agent_build_config.py](gateway/tests/host/test_agent_build_config.py)
- [infrastructure/analytics/usage_context.py](infrastructure/analytics/usage_context.py)
- [infrastructure/terminal/theme.py](infrastructure/terminal/theme.py)
- [integrations/github/__init__.py](integrations/github/__init__.py)
- [surfaces/cli/commands/integrations.py](surfaces/cli/commands/integrations.py)
- [surfaces/interactive_shell/command_registry/choice_prompt.py](surfaces/interactive_shell/command_registry/choice_prompt.py)
- [surfaces/interactive_shell/command_registry/loops_cmds.py](surfaces/interactive_shell/command_registry/loops_cmds.py)
- [surfaces/interactive_shell/runtime/action_turn.py](surfaces/interactive_shell/runtime/action_turn.py)
- [surfaces/interactive_shell/runtime/agent_harness_adapters.py](surfaces/interactive_shell/runtime/agent_harness_adapters.py)
- [surfaces/interactive_shell/runtime/background/workers.py](surfaces/interactive_shell/runtime/background/workers.py)
- [surfaces/interactive_shell/runtime/core/turn_accounting.py](surfaces/interactive_shell/runtime/core/turn_accounting.py)
- [surfaces/interactive_shell/runtime/loop_scheduler.py](surfaces/interactive_shell/runtime/loop_scheduler.py)
- [surfaces/interactive_shell/runtime/shell_agent.py](surfaces/interactive_shell/runtime/shell_agent.py)
- [surfaces/interactive_shell/runtime/shell_turn_execution.py](surfaces/interactive_shell/runtime/shell_turn_execution.py)
- [surfaces/interactive_shell/runtime/startup/deferred_work.py](surfaces/interactive_shell/runtime/startup/deferred_work.py)
- [surfaces/interactive_shell/runtime/startup/demo_picker.py](surfaces/interactive_shell/runtime/startup/demo_picker.py)
- [surfaces/interactive_shell/runtime/startup/initial_input.py](surfaces/interactive_shell/runtime/startup/initial_input.py)
- [surfaces/interactive_shell/runtime/startup/onboarding_telemetry.py](surfaces/interactive_shell/runtime/startup/onboarding_telemetry.py)
- [surfaces/interactive_shell/runtime/startup/tool_registry_prewarm.py](surfaces/interactive_shell/runtime/startup/tool_registry_prewarm.py)
- [surfaces/interactive_shell/runtime/subprocess_runner/background_task_executor.py](surfaces/interactive_shell/runtime/subprocess_runner/background_task_executor.py)
- [surfaces/interactive_shell/runtime/turn_host.py](surfaces/interactive_shell/runtime/turn_host.py)
- [surfaces/interactive_shell/runtime/turn_seams.py](surfaces/interactive_shell/runtime/turn_seams.py)
- [surfaces/interactive_shell/ui/handoff_questions.py](surfaces/interactive_shell/ui/handoff_questions.py)
- [surfaces/interactive_shell/ui/streaming/__init__.py](surfaces/interactive_shell/ui/streaming/__init__.py)
- [surfaces/interactive_shell/ui/streaming/closer.py](surfaces/interactive_shell/ui/streaming/closer.py)
- [surfaces/interactive_shell/ui/streaming/loop.py](surfaces/interactive_shell/ui/streaming/loop.py)
- [surfaces/interactive_shell/ui/streaming/renderer.py](surfaces/interactive_shell/ui/streaming/renderer.py)
- [surfaces/shared/integration_telemetry.py](surfaces/shared/integration_telemetry.py)
- [tests/analytics/test_cli_session_identity.py](tests/analytics/test_cli_session_identity.py)
- [tests/analytics/test_property_evidence.py](tests/analytics/test_property_evidence.py)
- [tests/analytics/test_usage_context.py](tests/analytics/test_usage_context.py)
- [tests/config/test_auth_enums.py](tests/config/test_auth_enums.py)
- [tests/config/test_secret_store.py](tests/config/test_secret_store.py)
- [tests/core/agent/orchestration/test_ask_choice_tool.py](tests/core/agent/orchestration/test_ask_choice_tool.py)
- [tests/core/agent_harness/test_developer_agent_api.py](tests/core/agent_harness/test_developer_agent_api.py)
- [tests/infrastructure/terminal/test_theme.py](tests/infrastructure/terminal/test_theme.py)
- [tests/interactive_shell/command_registry/test_choice_prompt_skip.py](tests/interactive_shell/command_registry/test_choice_prompt_skip.py)
- [tests/interactive_shell/command_registry/test_loops_run_result.py](tests/interactive_shell/command_registry/test_loops_run_result.py)
- [tests/interactive_shell/runtime/test_agent_harness_adapters.py](tests/interactive_shell/runtime/test_agent_harness_adapters.py)
- [tests/interactive_shell/runtime/test_deferred_startup_work.py](tests/interactive_shell/runtime/test_deferred_startup_work.py)
- [tests/interactive_shell/runtime/test_demo_picker.py](tests/interactive_shell/runtime/test_demo_picker.py)
- [tests/interactive_shell/runtime/test_loop_scheduler.py](tests/interactive_shell/runtime/test_loop_scheduler.py)
- [tests/interactive_shell/runtime/test_spinner_ticker.py](tests/interactive_shell/runtime/test_spinner_ticker.py)
- [tests/interactive_shell/telemetry/test_integration_snapshot.py](tests/interactive_shell/telemetry/test_integration_snapshot.py)
- [tests/interactive_shell/test_choice_prompt.py](tests/interactive_shell/test_choice_prompt.py)
- [tests/interactive_shell/test_shell_agent_build.py](tests/interactive_shell/test_shell_agent_build.py)
- [tests/interactive_shell/ui/test_handoff_questions.py](tests/interactive_shell/ui/test_handoff_questions.py)
- [tests/interactive_shell/ui/test_sign_in.py](tests/interactive_shell/ui/test_sign_in.py)
- [tests/interactive_shell/ui/test_streaming.py](tests/interactive_shell/ui/test_streaming.py)
- [tools/interactive_shell/actions/ask_choice.py](tools/interactive_shell/actions/ask_choice.py)

</details>



## Purpose and Scope

This page details the implementation of `surfaces/interactive_shell/runtime`, covering the shell turn execution pipeline, action turns, turn host orchestration, turn seams, agent harness adapters, shell agent build configuration, background workers, subprocess runner and REPL presenter, the startup sequence (account gate, demo picker, warmup, deferred work), and the loop scheduler.

---

## 1. Shell Turn Execution & Host

The interactive shell turn execution infrastructure coordinates incoming prompts, handles concurrency via daemon turn slots, and drives tool execution through the shared `TurnRunner`.

- `execute_shell_turn` coordinates the execution of an individual shell prompt by configuring a `TurnOutput` sink, attaching shell-specific approval hooks, and invoking the agent runner [surfaces/interactive_shell/runtime/shell_turn_execution.py:57-111]().
- `_DaemonTurnSlot` enforces that at most one blocking worker runs concurrently within the interactive runtime environment, providing synchronization primitives for thread handoffs [surfaces/interactive_shell/runtime/turn_host.py:77-127]().
- `run_agent_turn` sets up presentation parameters, manages prompt state updates, and dispatches turns to background threads safely [surfaces/interactive_shell/runtime/turn_host.py:5-9]().

### Diagram: Shell Turn Execution Pipeline

```mermaid
flowchart TD
    Input["User Prompt Input"]
    Host["run_agent_turn (turn_host.py)"]
    Slot["_DaemonTurnSlot (turn_host.py)"]
    Exec["execute_shell_turn (shell_turn_execution.py)"]
    Runner["TurnRunner (turn_runner.py)"]
    Sink["ShellOutputSink (agent_harness_adapters.py)"]

    Input --> Host
    Host --> Slot
    Slot --> Exec
    Exec --> Runner
    Runner --> Sink
```
Sources: [surfaces/interactive_shell/runtime/turn_host.py:5-180](), [surfaces/interactive_shell/runtime/shell_turn_execution.py:57-111]()

---

## 2. Action Turns & Turn Seams

Action turns provide optimized execution paths for direct tool invocation or deterministic command routing without traversing a full conversational planning loop.

- `run_action_tool_turn` executes a specific action tool or command directly within the REPL context [surfaces/interactive_shell/runtime/action_turn.py:65]() (or via delegated stubs).
- Turn seams (`turn_seams.py`) define clean modular boundaries between the shell runtime state and agent harness expectations, decoupling state mutation from stream rendering.

### Diagram: Natural Language to Code Entity Mapping (Turns)

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        UserText["'Run git status and inspect failure'"]
        SlashCmd["'/choose'"]
    end

    subgraph "Code Entity Space"
        TurnHost["run_agent_turn (turn_host.py)"]
        ExecTurn["execute_shell_turn (shell_turn_execution.py)"]
        ActionTurn["run_action_tool_turn (action_turn.py)"]
        SlashAdapter["slash_adapter (slash_adapter.py)"]
    end

    UserText --> TurnHost
    TurnHost --> ExecTurn
    ExecTurn --> ActionTurn
    SlashCmd --> SlashAdapter
```
Sources: [surfaces/interactive_shell/runtime/turn_host.py:5-9](), [surfaces/interactive_shell/runtime/shell_turn_execution.py:57-111](), [surfaces/interactive_shell/runtime/action_turn.py:1-70]()

Sources: [surfaces/interactive_shell/runtime/turn_host.py](), [surfaces/interactive_shell/runtime/shell_turn_execution.py](), [surfaces/interactive_shell/runtime/action_turn.py]()

---

## 3. Shell Agent Build Configuration & Adapters

The shell agent adapts the core agent harness to the interactive terminal environment.

- `shell_agent_build_config` establishes the component configuration (model clients, tool registries, and execution policies) used by the REPL [surfaces/interactive_shell/runtime/shell_agent.py:26]().
- `ShellOutputSink` bridges core agent streaming events to Rich-based console output renderers [surfaces/interactive_shell/runtime/agent_harness_adapters.py:24]().
- `ShellTurnAccounting` captures per-turn token metrics and execution summaries [surfaces/interactive_shell/runtime/core/turn_accounting.py:25]().

Sources: [surfaces/interactive_shell/runtime/shell_agent.py](), [surfaces/interactive_shell/runtime/agent_harness_adapters.py](), [surfaces/interactive_shell/runtime/core/turn_accounting.py]()

---

## 4. Startup Sequence & Startup Modules

The shell startup sequence initializes authentication gates, interactive demo pickers, environment warmup, and deferred background work.

- **Account Gate:** Verifies authentication credentials and account status before granting shell access.
- **Demo Picker:** Offers guided demo flows and workspace selections during initial run scenarios [surfaces/interactive_shell/runtime/startup/demo_picker.py:1-98]().
- **Warmup & Deferred Work:** Pre-fetches analysis artifacts and queues background initialization tasks to ensure snappy responsiveness upon launch [surfaces/interactive_shell/runtime/startup/analysis_prefetch.py:1-65]().

### Diagram: Natural Language to Code Entity Mapping (Startup)

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Welcome["'Welcome to OpenSRE Onboarding'"]
        DemoChoice["'Select Demo Repository'"]
    end

    subgraph "Code Entity Space"
        DemoPicker["offer_demo (demo_picker.py)"]
        ChoicePrompt["_cmd_choose (choice_prompt.py)"]
        Prefetch["prefetch_after_menu_answer (analysis_prefetch.py)"]
    end

    Welcome --> DemoPicker
    DemoPicker --> ChoicePrompt
    ChoicePrompt --> Prefetch
```
Sources: [surfaces/interactive_shell/runtime/startup/demo_picker.py:1-98](), [surfaces/interactive_shell/command_registry/choice_prompt.py:1-180](), [surfaces/interactive_shell/runtime/startup/analysis_prefetch.py:1-65]()

Sources: [surfaces/interactive_shell/runtime/startup/demo_picker.py](), [surfaces/interactive_shell/command_registry/choice_prompt.py](), [surfaces/interactive_shell/runtime/startup/analysis_prefetch.py]()

---

## 5. Background Workers & Subprocess Runner

Asynchronous background execution and subprocess management allow long-running operations to proceed without blocking the interactive terminal loop.

- `BackgroundTaskPool` manages thread-safe execution pools for asynchronous background investigations and monitoring tasks [surfaces/interactive_shell/runtime/background/workers.py:38]().
- Subprocess runners handle isolated command execution, standard I/O redirection, and timeout enforcement.

Sources: [surfaces/interactive_shell/runtime/background/workers.py]()

---

## 6. Loop Scheduler

The loop scheduler manages recurring tasks, scheduled health checks, and automated workflow triggers within the shell context.

- `loop_scheduler.py` coordinates background scheduling loops, ensuring that recurring skills and automated diagnostics run at configured intervals.

Sources: [surfaces/interactive_shell/runtime/loop_scheduler.py]()

---

# Page: Slash Command Registry

# Slash Command Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/repl_config.py](config/repl_config.py)
- [docs/getting-started/interactive-shell-commands.mdx](docs/getting-started/interactive-shell-commands.mdx)
- [integrations/github/login.py](integrations/github/login.py)
- [integrations/github/mcp_oauth.py](integrations/github/mcp_oauth.py)
- [surfaces/cli/account_auth.py](surfaces/cli/account_auth.py)
- [surfaces/cli/commands/account.py](surfaces/cli/commands/account.py)
- [surfaces/interactive_shell/command_registry/cli_parity.py](surfaces/interactive_shell/command_registry/cli_parity.py)
- [surfaces/interactive_shell/command_registry/integrations.py](surfaces/interactive_shell/command_registry/integrations.py)
- [surfaces/interactive_shell/command_registry/slash_catalog.py](surfaces/interactive_shell/command_registry/slash_catalog.py)
- [surfaces/interactive_shell/command_registry/theme.py](surfaces/interactive_shell/command_registry/theme.py)
- [surfaces/interactive_shell/command_registry/tools_cmds.py](surfaces/interactive_shell/command_registry/tools_cmds.py)
- [surfaces/interactive_shell/runtime/agent_presentation.py](surfaces/interactive_shell/runtime/agent_presentation.py)
- [surfaces/interactive_shell/ui/tool_browser.py](surfaces/interactive_shell/ui/tool_browser.py)
- [surfaces/shared/terminal/tables/tool_catalog.py](surfaces/shared/terminal/tables/tool_catalog.py)
- [tests/cli/test_account_command.py](tests/cli/test_account_command.py)
- [tests/cli/wizard/test_ui_style.py](tests/cli/wizard/test_ui_style.py)
- [tests/config/test_repl_config.py](tests/config/test_repl_config.py)
- [tests/core/agent/orchestration/test_slash_tool.py](tests/core/agent/orchestration/test_slash_tool.py)
- [tests/infrastructure/safety/guardrails/test_kill_switch_matrix.py](tests/infrastructure/safety/guardrails/test_kill_switch_matrix.py)
- [tests/integrations/test_github_login.py](tests/integrations/test_github_login.py)
- [tests/interactive_shell/command_registry/test_integration_browser.py](tests/interactive_shell/command_registry/test_integration_browser.py)
- [tests/interactive_shell/command_registry/test_suggestions.py](tests/interactive_shell/command_registry/test_suggestions.py)
- [tests/interactive_shell/command_registry/test_theme_cmd.py](tests/interactive_shell/command_registry/test_theme_cmd.py)
- [tests/interactive_shell/runtime/test_agent_presentation.py](tests/interactive_shell/runtime/test_agent_presentation.py)
- [tests/interactive_shell/runtime/test_controller_input_actions.py](tests/interactive_shell/runtime/test_controller_input_actions.py)
- [tests/interactive_shell/test_command_registry.py](tests/interactive_shell/test_command_registry.py)
- [tests/interactive_shell/test_commands.py](tests/interactive_shell/test_commands.py)
- [tests/interactive_shell/test_terminal_runtime_turns.py](tests/interactive_shell/test_terminal_runtime_turns.py)
- [tests/interactive_shell/ui/test_tool_browser.py](tests/interactive_shell/ui/test_tool_browser.py)
- [tests/tools/interactive_shell/test_slash_session_picker.py](tests/tools/interactive_shell/test_slash_session_picker.py)
- [tools/interactive_shell/actions/slash.py](tools/interactive_shell/actions/slash.py)
- [tools/interactive_shell/shared/slash_catalog.py](tools/interactive_shell/shared/slash_catalog.py)

</details>



## Purpose and Scope

The Slash Command Registry (`surfaces/interactive_shell/command_registry/`) provides the structural backbone for all meta-commands, interactive browsers, wizard triggers, and CLI parity commands executed within the OpenSRE interactive shell (REPL). It manages command discovery, parsing, execution dispatch, suggestion-based typo recovery, and the exclusive-stdin synchronization required by interactive prompts and inline pickers.

---

## Registry Architecture and Dispatch

The primary registry is stored in `surfaces/interactive_shell/command_registry/` [tests/interactive_shell/test_commands.py:26](), mapping canonical slash command strings (e.g., `"/integrations"`, `"/tools"`, `"/model"`) to structured `SlashCommand` definitions and handler callables.

When a user types a command starting with `/` in the terminal, or when the ReAct agent invokes `slash_invoke` [tools/interactive_shell/actions/slash.py:1](), the system routes the input through `dispatch_slash`.

```mermaid
graph TD
    subcode["Natural Language / REPL Input"]
    inputNode["User types '/integrations list' or agent calls slash_invoke"] --> dispatch["dispatch_slash() in surfaces/interactive_shell/command_registry/"]
    
    dispatch --> checkType{Command Type}
    
    checkType -->|Built-in / Handler| regHandler["Registry Handler surfaces/interactive_shell/command_registry/integrations.py"]
    checkType -->|CLI Parity| cliParity["cli_parity.py subprocess delegation"]
    checkType -->|Unknown / Typo| typo["resolve_literal_slash_typo() surfaces/interactive_shell/command_registry/suggestions.py"]
    
    regHandler --> recordRow["Record history row (type='slash', ok=True/False)"]
    cliParity --> recordRow
    typo --> recordRow
    
    recordRow --> modelObs["Return turn observation / tool output"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    classDef process fill:#fff,stroke:#333,stroke-width:1px;
    classDef decision fill:#fff,stroke:#333,stroke-width:1px;
    
    class dispatch,regHandler,cliParity,typo,recordRow,modelObs process;
    class checkType decision;
```
*Figure 1: Slash command dispatch and history logging flow.*

**Sources:**
- `surfaces/interactive_shell/command_registry/` [tests/interactive_shell/test_commands.py:26-26]()
- `tools/interactive_shell/actions/slash.py` [tools/interactive_shell/actions/slash.py:1-40]()
- `surfaces/interactive_shell/command_registry/suggestions.py` [surfaces/interactive_shell/command_registry/suggestions.py:11-16]()

---

## Exclusive-Stdin & Interactive Command Gating

Certain slash commands spawn interactive widgets, multi-step wizards, or raw-stdin pickers (such as `questionary` or `repl_choose_one`). If these run concurrently with the prompt loop's background terminal listener, terminal cursor position reports (`ESC[row;colR`) and keystrokes will leak into the input buffer. 

To prevent this race condition, OpenSRE enforces an **exclusive-stdin** policy via `turn_needs_exclusive_stdin` [tests/interactive_shell/test_terminal_runtime_turns.py:26-53]().

```mermaid
graph TD
    subcode["Runtime Input Gate"]
    inputSubmitted["InputSubmitted event in InteractiveShellController"] --> checkStdin["turn_needs_exclusive_stdin(text, session)"]
    
    checkStdin --> needsEx{Requires Exclusive Stdin?}
    
    needsEx -->|Yes| waitIdle["SubmitTurn(wait_until_idle=True)"]
    needsEx -->|No| normalTurn["SubmitTurn(wait_until_idle=False)"]
    
    waitIdle --> blockPrompt["Halt next prompt rendering until handler completes"]
    blockPrompt --> executeInteractive["Execute native inline picker / wizard / browser"]
    
    normalTurn --> standardTurnExec["Standard ReAct / Action turn execution"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    classDef process fill:#fff,stroke:#333,stroke-width:1px;
    classDef decision fill:#fff,stroke:#333,stroke-width:1px;
    
    class inputSubmitted,checkStdin,waitIdle,blockPrompt,executeInteractive,normalTurn,standardTurnExec process;
    class needsEx decision;
```
*Figure 2: Exclusive-stdin gating decision matrix for interactive shell turns.*

When the agent executes `slash_invoke` for a command that drives an interactive picker (e.g., `/auth login`, `/integrations setup`, `/mcp connect`), `_slash_drives_interactive_picker` checks if a TTY is active [tools/interactive_shell/actions/slash.py:57-81](). If so, the execution is deferred: it populates `session.terminal.pending_prompt_default` with the queued command string and sets `pending_prompt_autosubmit = True`, handing control back to the REPL loop to execute with dedicated terminal ownership [tests/core/agent/orchestration/test_slash_tool.py:62-87]().

**Sources:**
- `surfaces/interactive_shell/runtime/input_policy.py` [tests/interactive_shell/test_terminal_runtime_turns.py:12-13]()
- `tools/interactive_shell/actions/slash.py` [tools/interactive_shell/actions/slash.py:31-82]()
- `tests/core/agent/orchestration/test_slash_tool.py` [tests/core/agent/orchestration/test_slash_tool.py:62-87]()

---

## Major Browsers and Configuration Commands

### `/integrations` and `/tools` Browsers
- **`/integrations`**: Managed via `surfaces/interactive_shell/command_registry/integrations.py`, this handler supports subcommands like `list`, `setup`, `verify`, and `remove`. Removal invokes an inline picker (`_handle_remove`) with native TTY confirmation or headless fallback [surfaces/interactive_shell/command_registry/integrations.py:53-115]().
- **`/tools`**: Surfaces registered chat and action tools through the terminal tool catalog viewer (`surfaces/interactive_shell/ui/tool_browser.py`), displaying parameter schemas and integration bindings.

### Goal, Theme, and Model Management
- **`/goal`**: Manages the agent's active execution goal, supporting subcommands like `/goal set`, `/goal pause`, and `/goal clear` [tests/interactive_shell/runtime/test_controller_input_actions.py:71-114]().
- **`/theme`**: Controls terminal UI color schemes and visual presentation profiles [tests/interactive_shell/test_terminal_runtime_turns.py:42]().
- **`/model`**: Switches or inspects active LLM provider routing and model parameters, opening interactive pickers when invoked bare (`/model set`) [tests/interactive_shell/test_terminal_runtime_turns.py:39-45]().

**Sources:**
- `surfaces/interactive_shell/command_registry/integrations.py` [surfaces/interactive_shell/command_registry/integrations.py:1-115]()
- `surfaces/interactive_shell/ui/tool_browser.py` [surfaces/interactive_shell/ui/tool_browser.py:1-10]()
- `tests/interactive_shell/runtime/test_controller_input_actions.py` [tests/interactive_shell/runtime/test_controller_input_actions.py:71-114]()

---

## CLI Parity Commands

Commands that mirror CLI operations (`/update`, `/auth`, `/account`, `/cron`) delegate execution to the underlying Click CLI via subprocess wrapping in `surfaces/interactive_shell/command_registry/cli_parity.py` [surfaces/interactive_shell/command_registry/cli_parity.py:1-33]().

| Slash Command | Delegated CLI Action | Subprocess Handling |
| --- | --- | --- |
| `/update` | `opensre update` | Runs with `_UPDATE_SUBPROCESS_TIMEOUT_SECONDS` (300s timeout) [tests/interactive_shell/test_commands.py:122]() |
| `/auth status` / `login` | `opensre auth ...` | Captured child environment (`_captured_child_env`) with forced Rich color streams [surfaces/interactive_shell/command_registry/cli_parity.py:42-65]() |
| `/cron add/list/remove` | `opensre cron ...` | Output captured and piped through gutter formatting (`print_command_output`) [surfaces/interactive_shell/ui/__init__.py:1-25]() |

Non-zero exit codes or timeouts captured during subprocess delegation are intercepted so they do not crash the REPL session; instead, they record a failed outcome (`ok: false`) in the session history [tests/interactive_shell/test_commands.py:77-131]().

**Sources:**
- `surfaces/interactive_shell/command_registry/cli_parity.py` [surfaces/interactive_shell/command_registry/cli_parity.py:1-65]()
- `tests/interactive_shell/test_commands.py` [tests/interactive_shell/test_commands.py:77-131]()

---

## Help, Suggestions, and Typo Resilience

When an unknown slash command or malformed subcommand is entered, `surfaces/interactive_shell/command_registry/suggestions.py` provides typo recovery and guidance [tests/interactive_shell/command_registry/test_suggestions.py:11-16]().

- **`resolve_literal_slash_typo`**: Uses Levenshtein-distance matching against `SLASH_COMMANDS` keys to generate correction suggestions (e.g., *Did you mean `/model`?*) [tests/interactive_shell/command_registry/test_suggestions.py:34-48]().
- **`/?` Shortcut**: Serves as the canonical vim/less-style alias for `/help` [tests/interactive_shell/test_commands.py:176-177]().
- **Subcommand Validation**: Inspects argument vectors against valid subcommand schemas, returning structured error messages if required arguments are missing [tests/interactive_shell/command_registry/test_suggestions.py:106-112]().

**Sources:**
- `surfaces/interactive_shell/command_registry/suggestions.py` [surfaces/interactive_shell/command_registry/suggestions.py:1-16]()
- `tests/interactive_shell/command_registry/test_suggestions.py` [tests/interactive_shell/command_registry/test_suggestions.py:26-112]()

---

# Page: Shell Sessions, Resume & Account Gate

# Shell Sessions, Resume & Account Gate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/account.py](config/constants/account.py)
- [core/llm/shared/llm_retry.py](core/llm/shared/llm_retry.py)
- [docs/platform/sessions.mdx](docs/platform/sessions.mdx)
- [infrastructure/analytics/prompt_log/lifecycle.py](infrastructure/analytics/prompt_log/lifecycle.py)
- [surfaces/interactive_shell/command_registry/session_cmds/commands.py](surfaces/interactive_shell/command_registry/session_cmds/commands.py)
- [surfaces/interactive_shell/command_registry/session_cmds/list.py](surfaces/interactive_shell/command_registry/session_cmds/list.py)
- [surfaces/interactive_shell/command_registry/session_cmds/resume.py](surfaces/interactive_shell/command_registry/session_cmds/resume.py)
- [surfaces/interactive_shell/command_registry/session_cmds/resume_rendering.py](surfaces/interactive_shell/command_registry/session_cmds/resume_rendering.py)
- [surfaces/interactive_shell/runtime/startup/account_gate.py](surfaces/interactive_shell/runtime/startup/account_gate.py)
- [surfaces/interactive_shell/telemetry/__init__.py](surfaces/interactive_shell/telemetry/__init__.py)
- [surfaces/interactive_shell/telemetry/turn_outcome.py](surfaces/interactive_shell/telemetry/turn_outcome.py)
- [surfaces/interactive_shell/ui/resume_picker.py](surfaces/interactive_shell/ui/resume_picker.py)
- [surfaces/interactive_shell/ui/scrollable_picker.py](surfaces/interactive_shell/ui/scrollable_picker.py)
- [surfaces/interactive_shell/ui/session_picker.py](surfaces/interactive_shell/ui/session_picker.py)
- [surfaces/interactive_shell/ui/sessions.py](surfaces/interactive_shell/ui/sessions.py)
- [surfaces/interactive_shell/ui/sign_in.py](surfaces/interactive_shell/ui/sign_in.py)
- [surfaces/interactive_shell/ui/transcript.py](surfaces/interactive_shell/ui/transcript.py)
- [surfaces/shared/account_session.py](surfaces/shared/account_session.py)
- [tests/analytics/test_llm_credit_events.py](tests/analytics/test_llm_credit_events.py)
- [tests/interactive_shell/command_registry/test_sessions_cmd.py](tests/interactive_shell/command_registry/test_sessions_cmd.py)
- [tests/interactive_shell/runtime/test_account_gate.py](tests/interactive_shell/runtime/test_account_gate.py)
- [tests/interactive_shell/sessions/test_resume_scenarios.py](tests/interactive_shell/sessions/test_resume_scenarios.py)
- [tests/interactive_shell/telemetry/test_recorder.py](tests/interactive_shell/telemetry/test_recorder.py)
- [tests/interactive_shell/test_turn_outcome.py](tests/interactive_shell/test_turn_outcome.py)
- [tests/interactive_shell/ui/test_resume_picker.py](tests/interactive_shell/ui/test_resume_picker.py)
- [tests/shared/test_account_session.py](tests/shared/test_account_session.py)

</details>



## Purpose and Scope
This page documents the subsystem governing interactive shell sessions, session persistence, resumption scenarios, the mandatory webapp account sign-in gate, and shell telemetry (including turn outcome recording and the prompt log lifecycle). It covers the control flow from REPL startup authorization through historical session recovery (`/sessions`, `/resume`, `/new`) and analytical prompt logging.

Sources:
- `surfaces/interactive_shell/runtime/startup/account_gate.py:1-118`
- `surfaces/interactive_shell/command_registry/session_cmds/resume.py:1-204`

---

## 1. Account Sign-In Gate & REPL Admission

The production interactive shell cannot start without a validated OpenSRE account session. Upon launch, `pass_sign_in_gate()` evaluates whether the local environment holds a valid authentication token via `current_account_status()` defined in `surfaces/interactive_shell/runtime/startup/account_gate.py:19-24`.

### Account Session States and Validation
The webapp account session state machine governs admission:
- **`ACTIVE`**: A valid authentication token and metadata record exist in `account.json` (see `config/constants/account.py:8`).
- **`SIGNED_OUT`**: No active token is found; the terminal prompts the user to sign in or exit.
- **`UNAVAILABLE`**: The remote OpenSRE app URL could not be reached (timeout, 5xx, 429). The gate halts launch, preserves the saved login, and informs the user rather than forcing an invalid sign-in loop (`surfaces/interactive_shell/runtime/startup/account_gate.py:75-81`).

When a user initiates sign-in, `account_login()` invokes the canonical CLI process `opensre account login` with `OPENSRE_PARENT_INTERACTIVE_SHELL=1` injected into the environment (`surfaces/interactive_shell/runtime/startup/account_gate.py:31-52`).

```mermaid
graph TD
    Start["REPL Launch"] --> Check["pass_sign_in_gate()"]
    Check --> Status["current_account_status()"]
    Status --> StateEval{"Status State?"}
    
    StateEval -->|ACTIVE| Proceed["Proceed to REPL Startup"]
    StateEval -->|SIGNED_OUT| Prompt["run_sign_in_gate() TTY Prompt"]
    StateEval -->|UNAVAILABLE| Halt["Halt Launch & Preserve Saved Login"]
    
    Prompt --> Choice{"User Choice?"}
    Choice -->|Login| ExecLogin["account_login() -> subprocess.run(['opensre', 'account', 'login'])"]
    Choice -->|Exit| Abort["Exit Shell"]
    
    ExecLogin --> Validated{"account_is_signed_in()"}
    Validated -->|True| Proceed
    Validated -->|False| Prompt

    style Start fill:#f9f,stroke:#333,stroke-width:2px
    style Proceed fill:#bbf,stroke:#333,stroke-width:2px
    style Halt fill:#fbb,stroke:#333,stroke-width:2px
```
*Figure 1: Account Gate & Session Validation Control Flow*

Sources:
- `surfaces/interactive_shell/runtime/startup/account_gate.py:1-118`
- `config/constants/account.py:1-69`
- `tests/interactive_shell/runtime/test_account_gate.py:1-179`

---

## 2. Session Commands & Lifecycle Management (`/sessions`, `/resume`, `/new`)

Interactive shell sessions maintain state across turns using JSONL persistence stores (`JsonlSessionStore`) managed by core session primitives (`core/agent_harness/session/`). Slash commands provide inline control over session boundaries:

| Command | Action | Implementation Pointer |
| :--- | :--- | :--- |
| `/new` | Flushes current session state, instantiates a fresh `Session`, and starts a clean conversation workspace. | `surfaces/interactive_shell/command_registry/session_cmds/` |
| `/sessions` | Opens an interactive scrollable picker displaying recent session metadata, titles, and activity timestamps. | `surfaces/interactive_shell/ui/sessions.py` |
| `/resume [id]` | Loads a prior session from JSONL storage, locks execution boundaries, and replays history. | `surfaces/interactive_shell/command_registry/session_cmds/resume.py:1-204` |

Sources:
- `surfaces/interactive_shell/command_registry/session_cmds/resume.py:1-357`
- `tests/interactive_shell/sessions/test_resume_scenarios.py:1-193`

---

## 3. Resume Scenarios, Pickers & Replay Rendering

When `/resume` is invoked, either with a target session prefix or via the interactive picker `_interactive_resume_menu()`, the application executes a series of isolation and re-binding steps (`surfaces/interactive_shell/command_registry/session_cmds/resume.py:52-88`).

### Replay Data Flow
1. **Repository Lookup**: `default_session_repo().load_recent()` queries recent JSONL session logs (`surfaces/interactive_shell/command_registry/session_cmds/resume.py:54-72`).
2. **Lease Acquisition**: `session_execution_lock` ensures the target session file is not locked by another running background task or worker (`infrastructure/turn_host/session_lock.py`).
3. **State Rebinding**: `SessionManager.rebind_for_resume()` attaches the loaded session identity and restores accumulated context dictionaries and dangling tool intents (`surfaces/interactive_shell/command_registry/session_cmds/resume.py:135-141`).
4. **History Reconstruction**: `_collapse_turns()` folds bookkeeping append-only rows into distinct user-facing `_ReplayTurn` objects, preventing duplicate transcript rendering (`surfaces/interactive_shell/command_registry/session_cmds/resume_rendering.py:67-90`).

```mermaid
graph TD
    Slash["User types /resume"] --> Menu["_interactive_resume_menu()"]
    Menu --> Repo["default_session_repo().load_recent()"]
    Repo --> Picker["choose_resume_session() TTY Picker"]
    Picker --> Target["Selected session_id"]
    Target --> Lock["retain_session_execution_lock()"]
    Lock --> LoadData["Load JSONL Session File"]
    LoadData --> Rebind["SessionManager.rebind_for_resume()"]
    Rebind --> Collapse["_collapse_turns(history)"]
    Collapse --> Render["render_resumed_session_history()"]
    Render --> Live["REPL Ready for Next Turn"]

    style Slash fill:#f9f,stroke:#333,stroke-width:2px
    style Live fill:#bbf,stroke:#333,stroke-width:2px
```
*Figure 2: Session Resume & Turn Replay Pipeline*

Sources:
- `surfaces/interactive_shell/command_registry/session_cmds/resume.py:1-204`
- `surfaces/interactive_shell/command_registry/session_cmds/resume_rendering.py:1-186`
- `tests/interactive_shell/sessions/test_resume_scenarios.py:1-126`

---

## 4. Prompt History & Turn Outcome Telemetry

Every interaction in the REPL (whether agent turn or slash command) generates telemetry and outcome records. The `surfaces.interactive_shell.telemetry.turn_outcome` module parses and formats terminal turn results for both local audit logs and PostHog analytics (`surfaces/interactive_shell/telemetry/turn_outcome.py:1-161`).

### Summary-Only and Interactive Wizard Rules
- **Interactive Wizards**: Slash commands such as `/onboard`, `/setup`, and `/integrations setup` trigger interactive TTY sub-processes. Analytics capture structured success/failure outcomes rather than full interactive transcripts (`surfaces/interactive_shell/telemetry/turn_outcome.py:12-31`).
- **Summary-Only Commands**: Commands like `/help`, `/exit`, and `/quit` omit captured console text during analytics export to prevent noisy transcript replays (e.g., repeating spinner animation frames) (`surfaces/interactive_shell/telemetry/turn_outcome.py:39-53`).

```python
# Structured outcome parsing interface
def parse_terminal_turn_outcome(text: str) -> TerminalTurnOutcome | None:
    ...
```

Sources:
- `surfaces/interactive_shell/telemetry/turn_outcome.py:1-161`
- `tests/interactive_shell/test_turn_outcome.py:1-162`

---

## 5. Shell Telemetry & Prompt Log Lifecycle

Prompt execution and AI generation calls are tracked via `PromptRecorder` and managed across turn boundaries by `record_prompt_turn()` in `infrastructure/analytics/prompt_log/lifecycle.py:52-89`.

### Prompt Log Lifecycle
1. **Initialization**: `PromptRecorder.start()` evaluates `PromptLogConfig` settings and allocates a unique turn trace identifier (`infrastructure/analytics/prompt_log/recorder.py`).
2. **Context Binding**: `bound_repl_turn_context()` injects session and turn metadata into thread-local logging contexts (`infrastructure/analytics/prompt_log/lifecycle.py:67-69`).
3. **Execution & Redaction**: During turn execution, inputs and tool calls are captured. Prior to flushing, PII and API keys (such as `sk-ant-*` or bearer tokens) are redacted according to active sanitization policies (`tests/interactive_shell/telemetry/test_recorder.py:81-110`).
4. **Flushing & Emission**: Upon turn completion (or exception unwinding), `recorder.flush()` emits telemetry events to local JSONL logs and/or PostHog (`infrastructure/analytics/prompt_log/lifecycle.py:75-85`).

Sources:
- `infrastructure/analytics/prompt_log/lifecycle.py:1-89`
- `infrastructure/analytics/prompt_log/recorder.py`
- `tests/interactive_shell/telemetry/test_recorder.py:1-177`

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/analytics.py](config/constants/analytics.py)
- [infrastructure/analytics/METRICS.md](infrastructure/analytics/METRICS.md)
- [infrastructure/analytics/README.md](infrastructure/analytics/README.md)
- [infrastructure/analytics/capture.py](infrastructure/analytics/capture.py)
- [infrastructure/analytics/events.py](infrastructure/analytics/events.py)
- [infrastructure/analytics/prompt_log/recorder.py](infrastructure/analytics/prompt_log/recorder.py)
- [infrastructure/analytics/provider.py](infrastructure/analytics/provider.py)
- [infrastructure/analytics/react_turn.py](infrastructure/analytics/react_turn.py)
- [surfaces/cli/__main__.py](surfaces/cli/__main__.py)
- [surfaces/cli/app.py](surfaces/cli/app.py)
- [surfaces/cli/lifecycle/uninstall.py](surfaces/cli/lifecycle/uninstall.py)
- [surfaces/cli/telemetry.py](surfaces/cli/telemetry.py)
- [tests/analytics/_integrity_process.py](tests/analytics/_integrity_process.py)
- [tests/analytics/test_capture.py](tests/analytics/test_capture.py)
- [tests/analytics/test_integrity_environments.py](tests/analytics/test_integrity_environments.py)
- [tests/analytics/test_provider.py](tests/analytics/test_provider.py)
- [tests/analytics/test_react_turn.py](tests/analytics/test_react_turn.py)
- [tests/cli/test_exception_reporting.py](tests/cli/test_exception_reporting.py)
- [tests/cli/test_layout.py](tests/cli/test_layout.py)
- [tests/cli/test_main.py](tests/cli/test_main.py)
- [tests/cli/test_uninstall.py](tests/cli/test_uninstall.py)
- [tests/cli/test_version_cmd.py](tests/cli/test_version_cmd.py)

</details>



The `opensre` command-line interface (CLI) serves as the primary operational entry point for the open-source SRE agent. Built around the Python `click` library [surfaces/cli/app.py:17-17](), the CLI provides a modular command group structure [surfaces/cli/app.py:171-175]() backed by lazy loading groups (`LazyRichGroup`) [surfaces/cli/group.py]() and telemetry wrappers [surfaces/cli/telemetry.py](). When invoked without a subcommand in an interactive terminal [surfaces/cli/app.py:145-145](), it defaults to launching the interactive shell REPL [surfaces/cli/app.py:123-142]().

For deep technical details on specific command families, see the child pages:
- [Core Commands (ask, onboard, doctor, account, config)](#6.1)
- [Scheduling Commands (cron, work, scheduling)](#6.2)
- [Gateway, Remote Sync & Messaging Commands](#6.3)

---

## 1. CLI Architecture & Global Flags

The root command group is instantiated in `surfaces/cli/app.py` as `cli` using `click.group()` [surfaces/cli/app.py:171-175](). It handles global diagnostic options, version reporting [surfaces/cli/app.py:176-176](), and execution context injection.

### Global Options Table

| Flag | Description | Code Reference |
| :--- | :--- | :--- |
| `--json`, `-j` | Emit machine-readable JSON output structures. | [surfaces/cli/app.py:177-179]() |
| `--verbose` | Print extra diagnostic output. | [surfaces/cli/app.py:180-180]() |
| `--debug` | Print debug-level logs, traces, and internal state. | [surfaces/cli/app.py:181-181]() |
| `--yes`, `-y` | Auto-confirm all interactive prompts (CI/automation friendly). | [surfaces/cli/app.py:182-182]() |
| `--skip-onboarding` | Skip startup demo prompts (accessible later via `/demo`). | [surfaces/cli/app.py:183-188]() |
| `--interactive / --no-interactive` | Control whether the interactive REPL shell activates. | [surfaces/cli/app.py:189-193]() |
| `--resume SESSION-ID` | Resume a specific interactive shell session by ID or prefix. | [surfaces/cli/app.py:194-200]() |

```mermaid
graph TD
    CLI["cli (surfaces.cli.app)"] --> GF["Global Flags"]
    GF --> JSON["--json"]
    GF --> DBG["--debug"]
    GF --> YRS["--yes"]
    GF --> INT["--interactive"]
    GF --> RSM["--resume"]

    CLI --> GRP["LazyRichGroup (surfaces.cli.group)"]
    GRP --> REPL["Interactive Shell Launcher (surfaces.cli.app:_run_without_subcommand)"]
    GRP --> SUB["Registered Subcommands"]

    Sources: [surfaces/cli/app.py:123-200](), [surfaces/cli/group.py]()
```

Sources: [surfaces/cli/app.py:171-200]()

---

## 2. Entrypoint, Command Registration & Telemetry

The command-line lifecycle transitions from the system entrypoint through argument parsing, first-run verification, telemetry invocation tracking, and command dispatch.

```mermaid
graph LR
    subgraph "Execution Pipeline"
        S_ENT["main() - surfaces.entrypoint"] --> S_APP["cli() - surfaces.cli.app"]
        S_APP --> S_CAP["capture_cli_invoked() - surfaces.cli.telemetry"]
        S_CAP --> S_DIS["LazyRichGroup.list_commands()"]
        S_DIS --> S_RUN["Command Callback Dispatch"]
    end

    Sources: [surfaces/cli/app.py:86-103](), [surfaces/cli/telemetry.py]()
```

When any command is invoked, `_capture_accepted_cli_invocation()` records execution parameters, validates installation states via `capture_first_run_if_needed()`, and logs CLI usage to the telemetry pipeline [surfaces/cli/app.py:86-103](). Help texts and command layouts are custom-rendered using `RichGroup` and `render_help()` to organize output into logical tiers [surfaces/cli/layout.py:27-109]().

Sources: [surfaces/cli/app.py:86-103](), [surfaces/cli/layout.py:27-109](), [surfaces/cli/telemetry.py]()

---

## 3. Command Families & Subsystems

The command structure is partitioned into three major functional categories maintained across dedicated modules. Each family handles distinct operational domains of the SRE platform.

### Core Commands (`ask`, `onboard`, `doctor`, `account`, `config`)
Covers headless automated prompt processing (`ask`), interactive onboarding wizard flows (`onboard`), credential management (`account`), environmental diagnostics (`doctor`), and configuration parameters (`config`). 
- For details, see [Core Commands (ask, onboard, doctor, account, config)](#6.1).

### Scheduling Commands (`cron`, `work`, `scheduling`)
Manages recurring background operations, cron task synchronization (`cron add`, `list`, `status`, `run`, `remove`, `logs`), asynchronous work items, and scheduled analytical digest reports.
- For details, see [Scheduling Commands (cron, work, scheduling)](#6.2).

### Gateway, Remote Sync & Messaging Commands
Controls hosted agent communication transports (`gateway`), remote file storage synchronization (`remote-sync`), platform integrations, runtime guardrails, runbook automations, and CI repair background workers.
- For details, see [Gateway, Remote Sync & Messaging Commands](#6.3).

Sources: [surfaces/cli/app.py:1-380](), [tests/cli/test_main.py:1-194]()

---

# Page: Core Commands (ask, onboard, doctor, account, config)

# Core Commands (ask, onboard, doctor, account, config)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/account.py](config/constants/account.py)
- [config/version.py](config/version.py)
- [core/agent_harness/ports.py](core/agent_harness/ports.py)
- [core/agent_harness/tools/tool_provider.py](core/agent_harness/tools/tool_provider.py)
- [core/agent_harness/turns/headless_adapters.py](core/agent_harness/turns/headless_adapters.py)
- [core/agent_harness/turns/headless_build.py](core/agent_harness/turns/headless_build.py)
- [surfaces/cli/ask/file_input.py](surfaces/cli/ask/file_input.py)
- [surfaces/cli/ask/service.py](surfaces/cli/ask/service.py)
- [surfaces/cli/commands/ask.py](surfaces/cli/commands/ask.py)
- [surfaces/cli/commands/config.py](surfaces/cli/commands/config.py)
- [surfaces/cli/lifecycle/uninstall.py](surfaces/cli/lifecycle/uninstall.py)
- [surfaces/cli/startup.py](surfaces/cli/startup.py)
- [surfaces/interactive_shell/runtime/startup/account_gate.py](surfaces/interactive_shell/runtime/startup/account_gate.py)
- [surfaces/interactive_shell/ui/sign_in.py](surfaces/interactive_shell/ui/sign_in.py)
- [surfaces/shared/account_session.py](surfaces/shared/account_session.py)
- [surfaces/shared/terminal/output/labels.py](surfaces/shared/terminal/output/labels.py)
- [surfaces/shared/terminal/output/live_display.py](surfaces/shared/terminal/output/live_display.py)
- [surfaces/shared/terminal/output/renderers.py](surfaces/shared/terminal/output/renderers.py)
- [tests/cli/test_ask_command.py](tests/cli/test_ask_command.py)
- [tests/cli/test_ask_service.py](tests/cli/test_ask_service.py)
- [tests/cli/test_layout.py](tests/cli/test_layout.py)
- [tests/cli/test_startup.py](tests/cli/test_startup.py)
- [tests/cli/test_uninstall.py](tests/cli/test_uninstall.py)
- [tests/cli/test_update.py](tests/cli/test_update.py)
- [tests/core/agent_harness/test_headless_build.py](tests/core/agent_harness/test_headless_build.py)
- [tests/interactive_shell/runtime/test_account_gate.py](tests/interactive_shell/runtime/test_account_gate.py)
- [tests/interactive_shell/shell/test_policy.py](tests/interactive_shell/shell/test_policy.py)
- [tests/interactive_shell/shell/test_shell_display.py](tests/interactive_shell/shell/test_shell_display.py)
- [tests/interactive_shell/shell/test_shell_parsing.py](tests/interactive_shell/shell/test_shell_parsing.py)
- [tests/packaging/test_version.py](tests/packaging/test_version.py)
- [tests/shared/test_account_session.py](tests/shared/test_account_session.py)
- [tools/interactive_shell/shell/display.py](tools/interactive_shell/shell/display.py)
- [tools/interactive_shell/shell/parsing.py](tools/interactive_shell/shell/parsing.py)
- [tools/interactive_shell/shell/runner.py](tools/interactive_shell/shell/runner.py)

</details>



This section covers the core command-line surface of OpenSRE (`opensre`), focusing on the headless `ask` service and file input mechanisms, the onboarding wizard, authentication and account session management, the diagnostic `doctor` utility, configuration management, and lifecycle commands (`update`, `uninstall`, `version`, `package-smoke`, and `debug`).

---

## Headless `ask` Service & File Input

The headless `ask` service (`surfaces/cli/ask/service.py`) provides a non-interactive, programmatic interface to execute single-shot agent turns. Unlike the interactive REPL shell, `opensre ask` is designed for CLI scripting, CI/CD pipelines, API integrations, and JSON-formatted output generation.

### Key Functions and Classes
- **`run_ask()`**: Executes a single prompt turn under an isolated session manager, enforcing approval gates, capturing intermediate user choices, and returning a normalized `AskOutcome` [surfaces/cli/ask/service.py:151-200]().
- **`AskStatus` / `AskExitCode`**: Enumerations categorizing turn execution results (`success`, `needs_input`, `approval_denied`, `error`, `cancelled`) and their corresponding shell exit codes (e.g., `0` for success, `4` for `NEEDS_INPUT`, `130` for SIGINT) [surfaces/cli/ask/service.py:58-73]().
- **`AskOutcome`**: Structured data class holding the final status, assistant response text, denied tools, session ID, and structured questions if user intervention is required [surfaces/cli/ask/service.py:107-127]().
- **`AskFileInput`**: Handles multi-source file input injection into prompt payloads, allowing users to pass local files or stdin streams as contextual background to the agent [surfaces/cli/ask/file_input.py:1-50]().

### Ask Service Data Flow
```mermaid
graph TD
    subgraph "CLI Entrypoint"
        CLI["opensre ask [prompt]"]
    end

    subgraph "Ask Service Layer"
        SERVICE["ask.service.run_ask"]
        FILE_INPUT["ask.file_input.AskFileInput"]
        APPROVAL["ask.approval.build_approval_hooks"]
    end

    subgraph "Agent Core"
        SESSION["SessionManager / SessionCore"]
        RUNNER["HeadlessAgent.handle()"]
    end

    CLI --> SERVICE
    SERVICE --> FILE_INPUT
    FILE_INPUT --> SESSION
    SERVICE --> APPROVAL
    APPROVAL --> RUNNER
    RUNNER --> SERVICE
    SERVICE --> OUT["AskOutcome (JSON / Text)"]
```
Sources: [surfaces/cli/ask/service.py:1-209](), [surfaces/cli/ask/file_input.py:1-60]().

---

## Onboarding Wizard

The onboarding wizard (`surfaces/cli/wizard/`) guides users through initial setup, integration discovery, LLM provider credential configuration, and environment validation.

### Architecture & Configurators
- **Per-Category Configurators**: Modular setup flows for cloud providers (AWS, GCP), observability tools (Grafana, Datadog), databases, and workflow systems.
- **HTTP Probes & Validators**: Verifies connectivity and credential validity against target APIs before persisting configuration state.
- **Environment Synchronization**: Automatically updates `.env` files and local secure storage backends [config/constants/account.py:1-40]().

Sources: [surfaces/cli/wizard/](/) (implicit across CLI modules).

---

## Authentication & Account Management (`account`)

The `opensre account` command group manages personal OpenSRE account credentials, webapp sessions, authentication tokens, and credit balances.

### Account Seams & Storage
- **`account.json`**: Local metadata store located via `OPENSRE_ACCOUNT_METADATA_PATH` or default configuration paths [config/constants/account.py:8-10]().
- **`AccountRecord`**: Dataclass holding `user_id`, `organization_id`, `email`, `app_url`, and token expiration timestamps [tests/interactive_shell/test_account_gate.py:43-50]().
- **Login Flow (`opensre account login`)**: Initiates browser-based authentication against `/cli/auth/start`, exchanges tokens via `/api/auth/cli/exchange`, and validates the active session state (`AccountSessionState.ACTIVE`, `SIGNED_OUT`, `INVALID`, or `UNAVAILABLE`) [config/constants/account.py:18-21](), [tests/interactive_shell/test_account_gate.py:38-52]().

### Account Login Sequence
```mermaid
sequenceDiagram
    participant CLI as opensre account login
    participant Browser as External Browser
    participant Webapp as OpenSRE Webapp (/cli/auth/start)
    participant LocalStore as account.json

    CLI->>Webapp: GET /cli/auth/start
    Webapp-->>Browser: Redirect to sign-in page
    Browser->>Webapp: Authenticate credentials
    Webapp->>CLI: POST /api/auth/cli/exchange (Token)
    CLI->>LocalStore: Save AccountRecord (account.json)
    CLI-->>CLI: Verify current_account_status() == ACTIVE
```
Sources: [config/constants/account.py:8-22](), [surfaces/interactive_shell/runtime/startup/account_gate.py:19-52]().

---

## Environment Diagnostics (`doctor`)

The `opensre doctor` diagnostic command inspects the local runtime environment to ensure all prerequisites, binaries, and integrations are correctly configured.

### Diagnostic Checks
1. **Binary Validation**: Verifies that required system tools (`git`, `docker`, and vendor LLM CLIs) are present in `PATH` [integrations/llm_cli/binary_resolver.py:13-20]().
2. **Integration Health**: Iterates through registered integrations and pokes health endpoints to verify connectivity [tests/cli/test_main.py:57-61]().
3. **Environment & Secrets**: Validates `.env` syntax, required API keys, and local token permissions.
4. **Version Check**: Compares the current package version against the latest remote release using release metadata utilities [tests/cli/test_update.py:5-13]().

Sources: [tests/cli/test_main.py:52-78](), [surfaces/cli/app.py:16-17]().

---

## Configuration Management (`config`)

The `opensre config` command group enables inspection and modification of local configuration parameters, defaults, and feature flags.

- **Settings Resolution**: Merges environment variables, local JSON overrides, and default schemas.
- **Strict Validation**: Utilizes strict Pydantic-based configuration models to ensure type safety and fail-closed validation across all operational parameters.

Sources: [surfaces/cli/commands/config.py:1-50]().

---

## Lifecycle & Utility Commands (`update`, `uninstall`, `version`, `package-smoke`, `debug`)

### Update Management (`opensre update`)
The `opensre update` command checks for newer releases and manages binary or package upgrades.
- **`fetch_latest_version()`**: Queries the GitHub release endpoint or proxy to determine the latest available version [tests/cli/test_update.py:11-13]().
- **Platform-Specific Upgrades**: Executes shell install scripts (`curl | sh` on Unix, `iex` via PowerShell on Windows) or provides editable installation warnings [tests/cli/test_update.py:141-190]().

### Uninstall (`opensre uninstall`)
Safely removes OpenSRE binaries, local caches, and optional configuration stores.

### Version & Smoke Testing (`version`, `package-smoke`, `debug`)
- **`opensre version`**: Outputs detailed build info, Python version, commit SHA, and install channel/origin.
- **`opensre package-smoke`**: Runs an in-memory sanity check verifying that core modules, tool registries, and LLM factories initialize successfully without side effects.
- **`opensre debug`**: Enables verbose logging, tracebacks, and telemetry diagnostic dumps.

Sources: [tests/cli/test_update.py:1-196](), [surfaces/cli/lifecycle/update.py:1-100]().

---

# Page: Scheduling Commands (cron, work, scheduling)

# Scheduling Commands (cron, work, scheduling)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/skills-sync.yml](.github/workflows/skills-sync.yml)
- [bootstrap/adapters.py](bootstrap/adapters.py)
- [core/agent_harness/prompts/skills/snapshot/release_store.py](core/agent_harness/prompts/skills/snapshot/release_store.py)
- [core/agent_harness/spi/skill_releases.py](core/agent_harness/spi/skill_releases.py)
- [gateway/tests/runtime/test_scheduler_runners.py](gateway/tests/runtime/test_scheduler_runners.py)
- [infrastructure/scheduling/scheduler/loop_constants.py](infrastructure/scheduling/scheduler/loop_constants.py)
- [infrastructure/scheduling/scheduler/loop_prompt.py](infrastructure/scheduling/scheduler/loop_prompt.py)
- [infrastructure/scheduling/scheduler/loops.py](infrastructure/scheduling/scheduler/loops.py)
- [infrastructure/scheduling/scheduler/runner.py](infrastructure/scheduling/scheduler/runner.py)
- [infrastructure/scheduling/scheduler/runners.py](infrastructure/scheduling/scheduler/runners.py)
- [infrastructure/scheduling/scheduler/sources.py](infrastructure/scheduling/scheduler/sources.py)
- [infrastructure/scheduling/scheduler/storage/__init__.py](infrastructure/scheduling/scheduler/storage/__init__.py)
- [infrastructure/scheduling/scheduler/storage/run_store.py](infrastructure/scheduling/scheduler/storage/run_store.py)
- [infrastructure/scheduling/scheduler/storage/task_store.py](infrastructure/scheduling/scheduler/storage/task_store.py)
- [infrastructure/scheduling/scheduler/tasks.py](infrastructure/scheduling/scheduler/tasks.py)
- [infrastructure/scheduling/scheduler/types.py](infrastructure/scheduling/scheduler/types.py)
- [infrastructure/skills_registry/publish.py](infrastructure/skills_registry/publish.py)
- [infrastructure/skills_registry/puller.py](infrastructure/skills_registry/puller.py)
- [infrastructure/skills_registry/telemetry.py](infrastructure/skills_registry/telemetry.py)
- [integrations/scheduled_agent_bootstrap.py](integrations/scheduled_agent_bootstrap.py)
- [surfaces/cli/commands/cron.py](surfaces/cli/commands/cron.py)
- [surfaces/cli/commands/posthog_report.py](surfaces/cli/commands/posthog_report.py)
- [surfaces/cli/commands/sentry_digest.py](surfaces/cli/commands/sentry_digest.py)
- [surfaces/cli/commands/skills.py](surfaces/cli/commands/skills.py)
- [tests/bootstrap/test_adapters.py](tests/bootstrap/test_adapters.py)
- [tests/cli/test_cron_command.py](tests/cli/test_cron_command.py)
- [tests/infrastructure/skills_registry/test_publish.py](tests/infrastructure/skills_registry/test_publish.py)
- [tests/infrastructure/skills_registry/test_puller.py](tests/infrastructure/skills_registry/test_puller.py)
- [tests/scheduler/test_cron_rate_limit.py](tests/scheduler/test_cron_rate_limit.py)
- [tests/scheduler/test_executor.py](tests/scheduler/test_executor.py)
- [tests/scheduler/test_github_pr_sweep.py](tests/scheduler/test_github_pr_sweep.py)
- [tests/scheduler/test_run_store.py](tests/scheduler/test_run_store.py)
- [tests/scheduler/test_runner.py](tests/scheduler/test_runner.py)
- [tests/scheduler/test_task_store.py](tests/scheduler/test_task_store.py)
- [tests/scheduler/test_tasks.py](tests/scheduler/test_tasks.py)
- [tests/scheduler/test_types.py](tests/scheduler/test_types.py)

</details>



## Purpose and Scope

This page documents the CLI command families and underlying engine mechanisms for scheduling, cron tasks, work tracking, skill management, and specialized reporting runners in OpenSRE. It covers the `opensre cron`, `opensre work`, `opensre scheduling`, `opensre skills`, `opensre sentry`, and `opensre posthog` CLI surfaces, detailing how user-facing commands map to underlying storage (`task_store.py`, `run_store.py`), execution routines (`runner.py`), and integration delivery adapters (`bootstrap/adapters.py`).

Sources: `surfaces/cli/commands/cron.py:1-89`[], `infrastructure/scheduling/scheduler/runner.py:1-40`[], `bootstrap/adapters.py:1-50`[]

---

## 1. The `opensre cron` Command Group

The `opensre cron` group provides a terminal interface to create, list, execute, inspect, and remove scheduled tasks that deliver automated reports or execute agent workflows via messaging providers (Telegram, Slack, Discord, Rocket.Chat, Interactive Shell).

### Command Interface and Validation
- `opensre cron add`: Parses parameters such as `--name`, `--description`, `--kind`, `--cron`, `--tz`, `--provider`, `--chat-id`, `--window`, `--prompt`, `--template`, `--mode`, `--skill`, `--stateless`, and GitHub filters (`--owner`, `--repo`, `--branch`, `--pr`). It invokes validation logic to ensure correct scheduling syntax and prevent invalid combinations (e.g., rejecting generic work item reminders via `_reject_generic_work_item_reminder`).
- `opensre cron list`: Enumerates configured tasks from the task store, displaying their active cron expressions, target providers, and current statuses.
- `opensre cron status`: Inspects backlogs, pending run counts, and lock-file health.
- `opensre cron run`: Immediately triggers a named or targeted task outside its cron schedule.
- `opensre cron remove`: Deletes a task from the persistent task store.
- `opensre cron logs`: Streams or queries execution telemetry for completed runs.

```mermaid
graph TD
    A["User CLI Input"] --> B["opensre cron add<br/>surfaces/cli/commands/cron.py:92"]
    B --> C["_reject_generic_work_item_reminder<br/>surfaces/cli/commands/cron.py:75"]
    B --> D["validate_cron_and_timezone<br/>surfaces/cli/commands/scheduling.py:41"]
    B --> E["add_task<br/>infrastructure/scheduling/scheduler/storage/task_store.py"]
    F["opensre cron status"] --> G["get_backlog_snapshot<br/>infrastructure/scheduling/scheduler/storage/run_store.py:101"]
    F --> H["get_task_store_snapshot<br/>infrastructure/scheduling/scheduler/storage/backlog_status.py"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Natural Language Space to Code Entity Space mapping for `opensre cron` task addition and status querying.*

Sources: `surfaces/cli/commands/cron.py:1-207`[], `tests/cli/test_cron_command.py:28-62`[]

---

## 2. Task Storage and Execution Backlog

OpenSRE splits scheduled task metadata and execution run history across two persistence systems: a JSON-backed task definition store (`task_store.py`) protected by file locks, and a SQLite-backed leased execution record database (`run_store.py`).

### Storage Mechanics
- **Task Store (`task_store.py`)**: Stores `ScheduledTask` definitions (including ID, cron expression, timezone, provider, chat ID, and parameter dictionaries).
- **Run Store (`run_store.py`)**: Implements leased execution claims (`ExecutionClaim`) with owner tokens, lease expiration timestamps, and run histories (`TaskRun`). This prevents concurrent overlapping executions of the same task tick in multi-process or cluster deployments.
- **Backlog Tracking**: `get_backlog_snapshot` queries pending and expired claims to measure system throughput and oldest pending message delay.

```mermaid
graph TD
    Subsys["Scheduling Subsystem"] --> TaskStore["Task Store<br/>infrastructure/scheduling/scheduler/storage/task_store.py"]
    Subsys --> RunStore["Run Store SQLite<br/>infrastructure/scheduling/scheduler/storage/run_store.py"]
    TaskStore --> AddTask["add_task / update_task"]
    RunStore --> TryClaim["try_claim / complete_run"]
    RunStore --> Backlog["get_backlog_snapshot"]

    style Subsys fill:none,stroke:#000,stroke-width:1px
    style TaskStore fill:none,stroke:#000,stroke-width:1px
    style RunStore fill:none,stroke:#000,stroke-width:1px
    style AddTask fill:none,stroke:#000,stroke-width:1px
    style TryClaim fill:none,stroke:#000,stroke-width:1px
    style Backlog fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Persistence architecture separating static task definitions from leased execution state.*

Sources: `infrastructure/scheduling/scheduler/storage/run_store.py:1-100`[], `infrastructure/scheduling/scheduler/storage/__init__.py:1-44`[]

---

## 3. Work Commands & Reminders

The work command surface (`opensre work`) manages task execution items, manual loop items, and reminder schedules. Reminders are explicitly restricted to the work-item creation flow via callback checks like `_reject_generic_work_item_reminder` to guarantee correct ID association.

### Task Kinds and Triggers
Scheduled tasks can belong to several categories defined by `TaskKind`:
- `MANUAL_LOOP`: Recurring user-defined prompts or shipped loop templates (`StarterLoop`).
- `RECURRING_SKILL`: Executions pinned to an installed skill structure containing a `SKILL.md`.
- `GITHUB_PR_SWEEP`: Automated pull request reliability and status aggregation.
- `WORK_ITEM_REMINDER`: Date-triggered reminders configured with specific run timestamps (`DateTrigger`).

Sources: `surfaces/cli/commands/cron.py:75-85`[], `infrastructure/scheduling/scheduler/runner.py:78-94`[], `infrastructure/scheduling/scheduler/loops.py:82-106`[]

---

## 4. Scheduling & Skills CLI Subsystem

The `opensre scheduling` and `opensre skills` command groups manage skill bindings and recurring agent workflows. 

### Key Functions
- **Skill Pinning**: Associates installed skills with scheduled loops (`pin_recurring_skill`).
- **Template Resolution**: Validates and loads preset loop templates (`load_loop_template`, `loop_template_names`) that configure default prompt structures, cron intervals, and run modes (`report` vs. `agent`).
- **Delivery Adapters**: Bundles per-provider adapters via `scheduled_delivery_adapters()` in `bootstrap/adapters.py` to route outputs to Slack, Telegram, Discord, or Rocket.Chat.

Sources: `surfaces/cli/commands/skills.py:1-50`[], `bootstrap/adapters.py:45-85`[], `infrastructure/scheduling/scheduler/loops.py:153-186`[]

---

## 5. Specialized Runners: Sentry & PostHog

OpenSRE provides specialized reporting and monitoring runners outside the generic `cron` interface.

### Sentry Digest and Uptime Watch (`opensre sentry`)
- **Digest**: Scheduled morning digests summarize recent error spikes, alerts, and issue triage patterns using the summarizing-sentry-issues skill.
- **Uptime Watch**: Scheduled monitoring (`opensre sentry uptime watch add`) polls Sentry uptime monitors at short intervals (e.g., `*/5 * * * *`) and dispatches notifications strictly upon health transitions (up/down).
- **Implementation**: Managed via `surfaces/cli/commands/sentry_digest.py`, invoking `list_sentry_uptime_monitors` and formatting notices with `format_uptime_watch_active_message`.

### PostHog Report Runner (`opensre posthog`)
- Pulls product analytics events, usage metrics, and cohort statistics to deliver scheduled reports to messaging channels.

Sources: `surfaces/cli/commands/sentry_digest.py:1-182`[], `surfaces/cli/commands/posthog_report.py:1-50`[]

---

# Page: Gateway, Remote Sync & Messaging Commands

# Gateway, Remote Sync & Messaging Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.importlinter.strict](.importlinter.strict)
- [config/constants/gitlab.py](config/constants/gitlab.py)
- [config/constants/groundcover.py](config/constants/groundcover.py)
- [config/constants/vercel.py](config/constants/vercel.py)
- [core/agent_harness/session/persistence/contracts.py](core/agent_harness/session/persistence/contracts.py)
- [core/agent_harness/session/persistence/jsonl_repo.py](core/agent_harness/session/persistence/jsonl_repo.py)
- [core/agent_harness/session/persistence/jsonl_store.py](core/agent_harness/session/persistence/jsonl_store.py)
- [core/agent_harness/session/persistence/memory.py](core/agent_harness/session/persistence/memory.py)
- [integrations/_verifiers_loader.py](integrations/_verifiers_loader.py)
- [integrations/github/tools/ci_repair_run/root_cause.py](integrations/github/tools/ci_repair_run/root_cause.py)
- [integrations/gitlab/__init__.py](integrations/gitlab/__init__.py)
- [integrations/gitlab/client.py](integrations/gitlab/client.py)
- [integrations/gitlab/setup.py](integrations/gitlab/setup.py)
- [integrations/gitlab/verifier.py](integrations/gitlab/verifier.py)
- [integrations/groundcover/__init__.py](integrations/groundcover/__init__.py)
- [integrations/groundcover/config.py](integrations/groundcover/config.py)
- [integrations/groundcover/setup.py](integrations/groundcover/setup.py)
- [integrations/supabase/verifier.py](integrations/supabase/verifier.py)
- [integrations/vercel/client.py](integrations/vercel/client.py)
- [integrations/verification/__init__.py](integrations/verification/__init__.py)
- [integrations/yandex_cloud/availability.py](integrations/yandex_cloud/availability.py)
- [integrations/yandex_cloud/logging_client.py](integrations/yandex_cloud/logging_client.py)
- [integrations/yandex_cloud/monitoring_client.py](integrations/yandex_cloud/monitoring_client.py)
- [integrations/yandex_cloud/rest_client.py](integrations/yandex_cloud/rest_client.py)
- [surfaces/cli/commands/gateway.py](surfaces/cli/commands/gateway.py)
- [surfaces/cli/commands/remote_sync.py](surfaces/cli/commands/remote_sync.py)
- [surfaces/cli/wizard/components.py](surfaces/cli/wizard/components.py)
- [surfaces/cli/wizard/integration_validators/mcp_validators.py](surfaces/cli/wizard/integration_validators/mcp_validators.py)
- [surfaces/cli/wizard/integration_validators/shared.py](surfaces/cli/wizard/integration_validators/shared.py)
- [surfaces/cli/wizard/probes.py](surfaces/cli/wizard/probes.py)
- [surfaces/interactive_shell/command_registry/dispatch.py](surfaces/interactive_shell/command_registry/dispatch.py)
- [surfaces/interactive_shell/command_registry/remote_sync_cmds.py](surfaces/interactive_shell/command_registry/remote_sync_cmds.py)
- [surfaces/interactive_shell/command_registry/session_cmds/__init__.py](surfaces/interactive_shell/command_registry/session_cmds/__init__.py)
- [surfaces/interactive_shell/command_registry/session_cmds/lifecycle.py](surfaces/interactive_shell/command_registry/session_cmds/lifecycle.py)
- [tests/cli/test_gateway_command.py](tests/cli/test_gateway_command.py)
- [tests/cli/test_gateway_remote_sync.py](tests/cli/test_gateway_remote_sync.py)
- [tests/cli/test_remote_sync_command.py](tests/cli/test_remote_sync_command.py)
- [tests/core/agent_harness/session/_lock_soak_worker.py](tests/core/agent_harness/session/_lock_soak_worker.py)
- [tests/core/agent_harness/session/test_jsonl_store_lock_soak.py](tests/core/agent_harness/session/test_jsonl_store_lock_soak.py)
- [tests/filestorage/test_bucket_exposure.py](tests/filestorage/test_bucket_exposure.py)
- [tests/filestorage/test_exclusions.py](tests/filestorage/test_exclusions.py)
- [tests/filestorage/test_remote_sync.py](tests/filestorage/test_remote_sync.py)
- [tests/filestorage/test_service_and_registry.py](tests/filestorage/test_service_and_registry.py)
- [tests/integrations/test_gitlab.py](tests/integrations/test_gitlab.py)
- [tests/integrations/test_groundcover_integration.py](tests/integrations/test_groundcover_integration.py)
- [tests/integrations/test_verification_registry.py](tests/integrations/test_verification_registry.py)
- [tests/integrations/vercel/test_client.py](tests/integrations/vercel/test_client.py)
- [tests/interactive_shell/sessions/test_store.py](tests/interactive_shell/sessions/test_store.py)
- [tests/interactive_shell/test_remote_sync_cmds.py](tests/interactive_shell/test_remote_sync_cmds.py)
- [tests/shared/integrations_api.py](tests/shared/integrations_api.py)
- [tests/shared/test_integrations_api_border.py](tests/shared/test_integrations_api_border.py)

</details>



## Purpose and Scope
This section details the architecture, data flows, and implementation of OpenSRE's operational control plane commands and hosted infrastructure. This includes the hosted FastAPI `Gateway` service, the `remote-sync` object storage synchronization engine with terminal progress reporting, messaging transports, integration management, runtime guardrails, automated runbooks, and the background `ci_repair_worker` daemon.

---

## 1. Gateway & Hosted Investigation Service

The OpenSRE Gateway acts as the hosted multi-transport investigation controller. It coordinates asynchronous alert webhooks, manages session concurrency limits, and bridges incoming webhooks or messaging events into agent execution turns.

### 1.1 Gateway Lifecycle & Controller Composition
The `GatewayController` serves as the composition root for running gateway processes. It handles configuration profiles via `GATEWAY_PROFILE`, hydrates credentials, and instantiates worker subsystems `[gateway/core/lifecycle/controller.py:67-94]()`.

- **TurnRunner**: Manages agent turn execution threads and interfaces with a `TurnConcurrencyGate` to enforce per-instance execution slot limits `[gateway/core/lifecycle/controller.py:108-114]()`.
- **Transports & Web Surfaces**: Binds the FastAPI application for webhook ingress alongside chat poller threads (Slack, Telegram, Discord) `[gateway/startup.py:52-71]()`.
- **Scheduler Integration**: Optionally hosts the APScheduler-based cron/loop manager for recurring background tasks such as Sentry morning digests `[gateway/core/lifecycle/controller.py:117-121]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        StartGateway[""Start Hosted Gateway""]
        TurnIntake[""Process Inbound Alert/Prompt""]
    end

    subgraph "CodeEntitySpace"
        GC["GatewayController [gateway/core/lifecycle/controller.py:67]"]
        TR["TurnRunner [gateway/core/lifecycle/controller.py:108]"]
        TCG["TurnConcurrencyGate [gateway/core/lifecycle/controller.py:114]"]
        WS["start_web_server [gateway/startup.py:52]"]
    end

    StartGateway --> GC
    GC --> WS
    GC --> TR
    TR --> TCG
    TurnIntake --> TR
```
Sources: `[gateway/core/lifecycle/controller.py:67-121]`, `[gateway/startup.py:52-71]`

### 1.2 HTTP API & Investigation Persistence
The FastAPI application exposes endpoints for real-time investigation ingestion and management:
- **`POST /v1/prompt` / `/investigate`**: Accepts JSON alert payloads or user prompt streams, queuing them via `PromptQueue` for worker execution `[docs/deployment.mdx:72-83]()`.
- **Persistence**: Sessions default to local v2 JSONL files under `~/.opensre/sessions/`. For hosted multi-replica deployments, a shared `DATABASE_URL` (PostgreSQL) backs cross-instance storage `[config/constants/gateway.py:22-23]()`.

Sources: `[docs/deployment.mdx:47-83]`, `[config/constants/gateway.py:22-49]`

---

## 2. Remote-Sync & File Storage Engine

The `opensre remote-sync` command family mirrors conversations (`~/.opensre/sessions/`) and memory (`~/.opensre/memory/`) to private object stores (AWS S3, Google Cloud Storage, Azure Blob, Vercel Blob) without exposing sensitive credentials `[surfaces/cli/commands/remote_sync.py:36-43]()`, `[tests/filestorage/test_remote_sync.py:1-6]`.

### 2.1 Pull-Then-Push Protocol & Security Allowlist
The sync engine resolves synchronization direction and executes transfers using `ETag` and `last_modified` validations `[tests/filestorage/test_remote_sync.py:134-143]()`:
- **Direction Resolution**: Executes a pull phase to fetch remote alterations, followed by a push phase for local deltas (`run_remote_sync`) `[surfaces/cli/commands/remote_sync.py:66-68]`.
- **Credential Protection**: Strict allowlists prevent sensitive artifacts like `integrations.json` and `llm-auth.json` from leaving the host machine `[tests/filestorage/test_remote_sync.py:141-162]()`.
- **Parallel Uploads**: Governed by `OPENSRE_MAX_PARALLEL_UPLOADS` (defaulting to 10 threads) `[tests/filestorage/test_service_and_registry.py:11-16]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SyncCLI[""Execute opensre remote-sync sync""]
        ProgressReport[""Display Terminal Progress Bar""]
    end

    subgraph "CodeEntitySpace"
        Cmd["remote_sync_command [surfaces/cli/commands/remote_sync.py:36]"]
        SyncOp["run_remote_sync [infrastructure/filestorage/operations.py:24]"]
        Engine["run_sync [infrastructure/filestorage/engine.py:35]"]
        Prog["CliProgress [surfaces/cli/commands/remote_sync_progress.py]"]
    end

    SyncCLI --> Cmd
    Cmd --> SyncOp
    SyncOp --> Engine
    Engine --> Prog
    Prog --> ProgressReport
```
Sources: `[surfaces/cli/commands/remote_sync.py:36-83]`, `[tests/filestorage/test_remote_sync.py:141-162]`, `[infrastructure/filestorage/operations.py:24]`

Sources: `[surfaces/cli/commands/remote_sync.py:36-83]`, `[tests/filestorage/test_remote_sync.py:141-162]`

---

## 3. Messaging, Integrations & Guardrails Commands

OpenSRE manages external integrations, interactive notifications, and safety controls via dedicated command groups.

### 3.1 Messaging & Chat Transports
Messaging transports are driven by background polling daemons or webhook receivers in `gateway/transports/`:
- **Slack**: Uses Socket Mode dispatchers to handle thread history, heartbeats, and turn outputs `[gateway/transports/slack.py]()`.
- **Telegram & Discord**: Manage background polling, session rotations, security allowlists, and notification dispatching `[gateway/transports/telegram.py]()`.

### 3.2 Integrations & Verification
The `opensre integrations` and `opensre doctor` command suites validate vendor connectivity:
- **Integration Registries**: Dynamically load configuration models from `integrations/registry.py` and run health probes `[integrations/registry.py]()`.
- **Verification Adapters**: Execute automated test queries against connected third-party platforms (Datadog, Grafana, AWS, GitHub) via the verification registry `[integrations/_verifiers_loader.py]()`.

### 3.3 Guardrails & Kill Switch
The infrastructure safety layer (`infrastructure/safety/`) enforces runtime guardrails:
- **Guardrails Engine**: Intercepts high-risk tool invocations (such as destructive shell operations or cloud resource deletions) and requires explicit confirmation or policy preclearance `[surfaces/interactive_shell/command_registry/dispatch.py:120-128]()`.
- **Kill Switch**: Provides an instant abort mechanism that halts active turn execution across all worker threads.

Sources: `[gateway/transports/slack.py]()`, `[gateway/transports/telegram.py]()`, `[integrations/registry.py]()`, `[surfaces/interactive_shell/command_registry/dispatch.py:120-128]`

---

## 4. Runbooks, CI Repair Worker & Scheduling Commands

Operational automation relies on background execution workers and structured runbook interpreters.

### 4.1 CI Repair Worker & Automated CI Fix
The `ci_repair_worker` command orchestrates automated continuous integration diagnostics and remediation:
- **CI Repair Loop**: The supervisor (`ci_repair_loop`) monitors failing GitHub Actions runs, extracts error logs, and runs root-cause analysis (`integrations/github/tools/ci_repair_run/root_cause.py`) `[integrations/github/tools/ci_repair_run/root_cause.py:60-86]()`.
- **CI Fix Runner**: Applies targeted code patches via coding agent adapters, verifies fixes against local git state or remote check suites, and manages the pull request shipping flow `[integrations/github/tools/ci_repair_loop/storage.py]()`.

### 4.2 Scheduling & Runbooks
- **Cron Subsystem**: Manages recurring tasks (`opensre cron add`, `list`, `run`) backed by APScheduler and a SQLite task store `[surfaces/cli/commands/cron.py]()`.
- **Runbook Guidance**: Attaches YAML/Markdown SRE runbooks to agent tool execution contexts, allowing the agent to follow verified organizational playbooks during live incidents.

Sources: `[integrations/github/tools/ci_repair_run/root_cause.py:60-86]`, `[integrations/github/tools/ci_repair_loop/storage.py]()`

---

## 5. CLI Command Reference Summary

The following table summarizes the CLI command families managed across surfaces and infrastructure adapters:

| Command Group | Subcommand / Action | Target Module / Purpose |
| :--- | :--- | :--- |
| `opensre gateway` | `start`, `stop`, `status` | Controls the hosted FastAPI investigation server and messaging pollers `[surfaces/cli/commands/gateway.py]()`. |
| `opensre remote-sync` | `setup`, `status`, `sync` | Mirrors sessions and memory to S3/GCS object stores with progress bars `[surfaces/cli/commands/remote_sync.py:36-174]()`. |
| `opensre integrations` | `verify`, `list`, `setup` | Manages and probes external vendor integrations `[surfaces/cli/commands/integrations.py]()`. |
| `opensre cron` | `add`, `list`, `run`, `remove` | Schedules recurring maintenance loops and background tasks `[surfaces/cli/commands/cron.py]()`. |
| `opensre ci_repair_worker` | `run`, `supervisor` | Executes automated CI analysis, patch generation, and verification `[integrations/github/tools/ci_repair_loop/storage.py]()`. |

Sources: `[surfaces/cli/commands/remote_sync.py:36-174]`, `[surfaces/cli/commands/gateway.py]()`, `[surfaces/cli/commands/cron.py]()`

---

# Page: Scheduling & Background Loops

# Scheduling & Background Loops

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/scheduler.py](config/constants/scheduler.py)
- [docs/platform/cron.mdx](docs/platform/cron.mdx)
- [infrastructure/scheduling/scheduler/loop_constants.py](infrastructure/scheduling/scheduler/loop_constants.py)
- [infrastructure/scheduling/scheduler/loop_prompt.py](infrastructure/scheduling/scheduler/loop_prompt.py)
- [infrastructure/scheduling/scheduler/loops.py](infrastructure/scheduling/scheduler/loops.py)
- [infrastructure/scheduling/scheduler/previous_runs.py](infrastructure/scheduling/scheduler/previous_runs.py)
- [infrastructure/scheduling/scheduler/runner.py](infrastructure/scheduling/scheduler/runner.py)
- [infrastructure/scheduling/scheduler/storage/__init__.py](infrastructure/scheduling/scheduler/storage/__init__.py)
- [infrastructure/scheduling/scheduler/storage/run_store.py](infrastructure/scheduling/scheduler/storage/run_store.py)
- [infrastructure/scheduling/scheduler/storage/task_store.py](infrastructure/scheduling/scheduler/storage/task_store.py)
- [infrastructure/scheduling/scheduler/types.py](infrastructure/scheduling/scheduler/types.py)
- [integrations/github/repair_outcomes.py](integrations/github/repair_outcomes.py)
- [integrations/github/tools/work_status.py](integrations/github/tools/work_status.py)
- [integrations/manual_loop_runner.py](integrations/manual_loop_runner.py)
- [integrations/scheduled_outcomes.py](integrations/scheduled_outcomes.py)
- [surfaces/cli/commands/cron.py](surfaces/cli/commands/cron.py)
- [tests/cli/test_cron_command.py](tests/cli/test_cron_command.py)
- [tests/integrations/test_manual_loop_runner.py](tests/integrations/test_manual_loop_runner.py)
- [tests/scheduler/test_cron_rate_limit.py](tests/scheduler/test_cron_rate_limit.py)
- [tests/scheduler/test_executor.py](tests/scheduler/test_executor.py)
- [tests/scheduler/test_previous_runs.py](tests/scheduler/test_previous_runs.py)
- [tests/scheduler/test_run_store.py](tests/scheduler/test_run_store.py)
- [tests/scheduler/test_runner.py](tests/scheduler/test_runner.py)
- [tests/scheduler/test_task_store.py](tests/scheduler/test_task_store.py)
- [tests/scheduler/test_types.py](tests/scheduler/test_types.py)
- [tests/scheduler/test_work_outcomes.py](tests/scheduler/test_work_outcomes.py)
- [tests/tools/test_github_workflow_tools.py](tests/tools/test_github_workflow_tools.py)

</details>



## Purpose & Scope

The scheduling subsystem in OpenSRE automates recurring operations, cron-driven reports, agent loops, and background tasks. It coordinates time-based execution through APScheduler-backed runners, maintains task persistence via JSON task stores and SQLite run history, and delivers generated insights and repair actions across multiple messaging providers (Telegram, Slack, Discord, Rocket.Chat, and the interactive shell).

This parent page provides a high-level architectural overview of the scheduling subsystem. For deep technical details, refer to the child pages:
- [Scheduler Engine & Storage](#7.1)
- [Loops, Recurring Skills & Outcomes](#7.2)

Sources: [surfaces/cli/commands/cron.py:1-40](), [infrastructure/scheduling/scheduler/runner.py:1-65]()

---

## Architecture & Big Picture

The scheduling subsystem bridges background triggers with the OpenSRE agent harness and messaging integration layers. Tasks are managed via the CLI (`opensre cron`) or defined programmatically, stored durably, and dispatched by a blocking runner that coordinates worker concurrency and fenced execution leases.

```mermaid
graph TD
    sub5["Surfaces"]
    sub5 -->|"opensre cron add"| A["surfaces/cli/commands/cron.py"]
    
    sub1["Storage Layer"]
    A -->|"Persists"| B["infrastructure/scheduling/scheduler/storage/task_store.py"]
    A -->|"Persists"| C["infrastructure/scheduling/scheduler/storage/run_store.py"]

    sub2["Execution Engine"]
    D["infrastructure/scheduling/scheduler/runner.py"] -->|"Triggers via APScheduler"| E["infrastructure/scheduling/scheduler/executor.py"]
    B -->|"Loads Tasks"| D
    C -->|"Claims Runs"| E

    sub3["Runner & Integration"]
    E -->|"Executes"| F["integrations/manual_loop_runner.py"]
    E -->|"Delivers"| G["infrastructure/scheduling/scheduler/delivery_bundle.py"]

    Sources: surfaces/cli/commands/cron.py:87-113, infrastructure/scheduling/scheduler/runner.py:1-64, infrastructure/scheduling/scheduler/storage/run_store.py:1-35
```
Sources: [surfaces/cli/commands/cron.py:87-113](), [infrastructure/scheduling/scheduler/runner.py:1-64](), [infrastructure/scheduling/scheduler/storage/run_store.py:1-35]()

---

## 7.1. Scheduler Engine & Storage

The scheduler engine utilizes an APScheduler-backed blocking runner to evaluate cron expressions and time triggers. It handles process reloads, task re-syncing, claim leases with fencing tokens, and execution concurrency limits.

For complete technical specifications—including SQLite run history mechanics, JSON task stores, rate limiting, and core data types (`ScheduledTask`, `TaskKind`, `Provider`, `TaskRun`)—see [Scheduler Engine & Storage](#7.1).

Sources: [infrastructure/scheduling/scheduler/runner.py:1-170](), [infrastructure/scheduling/scheduler/storage/run_store.py:71-100]()

---

## 7.2. Loops, Recurring Skills & Outcomes

Background loops execute recurring instructions or workflows (`manual_loop`, `recurring_skill`, `github_pr_sweep`, etc.) without requiring interactive user sessions. They process templates (`pr-ci`, `main-ci`, `code-scanning`, `merge-conflicts`), maintain history contexts, record repair outcomes, and queue deliveries.

```mermaid
graph TD
    sub4["Execution Dispatch"]
    H["infrastructure/scheduling/scheduler/executor.py"] -->|"Dispatches manual loop"| I["integrations/manual_loop_runner.py"]
    
    sub6["Work & Outcomes"]
    I -->|"Scores run"| J["integrations/scheduled_outcomes.py"]
    I -->|"Reads history"| K["infrastructure/scheduling/scheduler/previous_runs.py"]
    
    sub7["Delivery Routing"]
    J -->|"Proposes delivery"| L["infrastructure/scheduling/scheduler/delivery_bundle.py"]

    Sources: infrastructure/scheduling/scheduler/executor.py:31-40, integrations/manual_loop_runner.py:1-35, integrations/scheduled_outcomes.py:1-25
```
Sources: [infrastructure/scheduling/scheduler/executor.py:31-40](), [integrations/manual_loop_runner.py:1-35](), [integrations/scheduled_outcomes.py:1-25]()

For details on manual loop execution, loop templates, repair outcomes, pending delivery offers, and sweep loops (such as the GitHub PR sweep and Sentry morning digest), see [Loops, Recurring Skills & Outcomes](#7.2).

Sources: [integrations/manual_loop_runner.py:1-120](), [docs/platform/cron.mdx:1-131]()

---

# Page: Scheduler Engine & Storage

# Scheduler Engine & Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/paths.py](config/constants/paths.py)
- [config/constants/tenancy.py](config/constants/tenancy.py)
- [core/agent_harness/__init__.py](core/agent_harness/__init__.py)
- [core/agent_harness/harness.py](core/agent_harness/harness.py)
- [gateway/core/lifecycle/controller.py](gateway/core/lifecycle/controller.py)
- [gateway/tests/conftest.py](gateway/tests/conftest.py)
- [gateway/tests/runtime/test_controller.py](gateway/tests/runtime/test_controller.py)
- [gateway/tests/runtime/test_credential_hydration.py](gateway/tests/runtime/test_credential_hydration.py)
- [gateway/tests/web/test_webapp.py](gateway/tests/web/test_webapp.py)
- [gateway/web/webapp.py](gateway/web/webapp.py)
- [infrastructure/observability/trace/submitted_messages.py](infrastructure/observability/trace/submitted_messages.py)
- [infrastructure/scheduling/scheduler/claim_lease.py](infrastructure/scheduling/scheduler/claim_lease.py)
- [infrastructure/scheduling/scheduler/executor.py](infrastructure/scheduling/scheduler/executor.py)
- [infrastructure/scheduling/scheduler/loop_constants.py](infrastructure/scheduling/scheduler/loop_constants.py)
- [infrastructure/scheduling/scheduler/loop_prompt.py](infrastructure/scheduling/scheduler/loop_prompt.py)
- [infrastructure/scheduling/scheduler/loops.py](infrastructure/scheduling/scheduler/loops.py)
- [infrastructure/scheduling/scheduler/run_history.py](infrastructure/scheduling/scheduler/run_history.py)
- [infrastructure/scheduling/scheduler/runner.py](infrastructure/scheduling/scheduler/runner.py)
- [infrastructure/scheduling/scheduler/storage/__init__.py](infrastructure/scheduling/scheduler/storage/__init__.py)
- [infrastructure/scheduling/scheduler/storage/run_record_store.py](infrastructure/scheduling/scheduler/storage/run_record_store.py)
- [infrastructure/scheduling/scheduler/storage/run_store.py](infrastructure/scheduling/scheduler/storage/run_store.py)
- [infrastructure/scheduling/scheduler/storage/task_store.py](infrastructure/scheduling/scheduler/storage/task_store.py)
- [infrastructure/scheduling/scheduler/types.py](infrastructure/scheduling/scheduler/types.py)
- [integrations/github/pr_sweep_runner.py](integrations/github/pr_sweep_runner.py)
- [integrations/posthog/report_runner.py](integrations/posthog/report_runner.py)
- [integrations/sentry/morning_digest_runner.py](integrations/sentry/morning_digest_runner.py)
- [main.py](main.py)
- [surfaces/cli/commands/cron.py](surfaces/cli/commands/cron.py)
- [tests/cli/test_cron_command.py](tests/cli/test_cron_command.py)
- [tests/config/test_context_home.py](tests/config/test_context_home.py)
- [tests/config/test_opensre_home.py](tests/config/test_opensre_home.py)
- [tests/core/agent_harness/test_harness_start.py](tests/core/agent_harness/test_harness_start.py)
- [tests/scheduler/test_claim_lease.py](tests/scheduler/test_claim_lease.py)
- [tests/scheduler/test_cron_rate_limit.py](tests/scheduler/test_cron_rate_limit.py)
- [tests/scheduler/test_executor.py](tests/scheduler/test_executor.py)
- [tests/scheduler/test_run_history.py](tests/scheduler/test_run_history.py)
- [tests/scheduler/test_run_store.py](tests/scheduler/test_run_store.py)
- [tests/scheduler/test_runner.py](tests/scheduler/test_runner.py)
- [tests/scheduler/test_task_store.py](tests/scheduler/test_task_store.py)
- [tests/scheduler/test_types.py](tests/scheduler/test_types.py)

</details>



This wiki page details the architecture and implementation of the OpenSRE scheduling subsystem (`infrastructure/scheduling/scheduler/`), which manages cron-driven background tasks, recurring skills, operational loops, message delivery persistence, and execution fencing across distributed runner instances.

---

## 1. Core Types & Data Models

The scheduler domain relies on precise immutable types defined in `infrastructure/scheduling/scheduler/types.py`. These represent task definitions, execution run records, target messaging platforms, and behavioral categories (`TaskKind`).

*   **`TaskKind`**: Categorizes tasks into execution behaviors such as `MANUAL_LOOP`, `RECURRING_SKILL`, `GITHUB_PR_SWEEP`, `SENTRY_MORNING_DIGEST`, and `WORK_ITEM_REMINDER` [infrastructure/scheduling/scheduler/types.py:1-65]().
*   **`Provider`**: Specifies the target messaging or interaction transport (e.g., `TELEGRAM`, `SLACK`, `DISCORD`, `ROCKETCHAT`, `INTERACTIVE_SHELL`) [infrastructure/scheduling/scheduler/types.py:1-65]().
*   **`ScheduledTask`**: A frozen data structure representing a persistent task configuration, containing its schedule cron expression, timezone, destination provider, chat ID, task kind, and variable parameter payload [infrastructure/scheduling/scheduler/types.py:1-65]().
*   **`TaskRun`**: Captures a specific invocation attempt, recording statuses like `PENDING`, `RUNNING`, `SUCCESS`, `FAILED`, or `SKIPPED`, along with metrics, error messages, and activity reports [infrastructure/scheduling/scheduler/types.py:1-65]().

```
+-------------------------------------------------------------------------+
|                  infrastructure/scheduling/scheduler/types.py           |
+-------------------------------------------------------------------------+
| TaskKind (Enum)                                                         |
|   ├── MANUAL_LOOP                                                       |
|   ├── RECURRING_SKILL                                                   |
|   ├── GITHUB_PR_SWEEP                                                   |
|   └── SENTRY_MORNING_DIGEST                                             |
+-------------------------------------------------------------------------+
| Provider (Enum)                                                         |
|   ├── TELEGRAM                                                          |
|   ├── SLACK                                                             |
|   └── INTERACTIVE_SHELL                                                 |
+-------------------------------------------------------------------------+
| ScheduledTask (Frozen Dataclass)                                        |
|   ├── id: str                                                           |
|   ├── kind: TaskKind                                                    |
|   ├── cron: str                                                         |
|   ├── timezone: str                                                     |
|   ├── provider: Provider                                                |
|   └── params: dict[str, str]                                            |
+-------------------------------------------------------------------------+
```

Sources: `[infrastructure/scheduling/scheduler/types.py:1-65]()`

---

## 2. Storage Architecture: JSON Task Store & SQLite Run Store

Task configurations and execution run histories are separated into two persistent storage layers: a JSON file store backed by `filelock` for task definitions, and a SQLite database for transaction-safe leased execution claims and run records.

### Task Store (`task_store.py`)
Task definitions are persisted as serialized JSON documents. Writes and reads acquire a strict file lock to prevent race conditions during CLI mutations (e.g., `opensre cron add`) and background reloading.

### Run Store (`run_store.py`)
Execution state, deduplication locks, lease expirations, and historical run attempts are managed in SQLite via `infrastructure/scheduling/scheduler/storage/run_store.py`.

```mermaid
graph TD
    subcode["Code Entity Space"]
    CLI["opensre cron add/remove<br/>surfaces/cli/commands/cron.py"] --> TS["task_store.py<br/>add_task / update_task"]
    TS --> JSON["scheduler_tasks.json<br/>(JSON + FileLock)"]

    Sched["APScheduler Runner<br/>infrastructure/scheduling/scheduler/runner.py"] --> Ex["executor.py<br/>execute_task"]
    Ex --> RS["run_store.py<br/>try_claim / complete_run"]
    RS --> DB["scheduler.db<br/>(SQLite task_runs table)"]
```
*Figure 1: Task and Run Storage Data Flow mapping architectural components to code symbols.*

Sources: `[infrastructure/scheduling/scheduler/storage/run_store.py:1-100]()`, `[surfaces/cli/commands/cron.py:1-110]()`

---

## 3. Scheduler Engine & APScheduler Runner

The scheduler engine (`infrastructure/scheduling/scheduler/runner.py`) uses `APScheduler` wrapped around a bounded thread pool executor to fire scheduled events reliably.

### Key Implementation Components
*   **`_build_scheduler()`**: Constructs an APScheduler instance configured with `ScheduledThreadPoolExecutor` and constrained by concurrency boundaries [infrastructure/scheduling/scheduler/runner.py:155-171]().
*   **`configured_scheduled_run_limit()`**: Reads `OPENSRE_SCHEDULER_MAX_CONCURRENT_RUNS_ENV` to bound simultaneous task executions, defaulting to `2` [infrastructure/scheduling/scheduler/runner.py:135-153]().
*   **`_scheduled_job()`**: The primary callback invoked by APScheduler on each cron tick. It computes a canonical UTC `fire_time` string and submits an atomic task execution claim [infrastructure/scheduling/scheduler/runner.py:173-190]().

Sources: `[infrastructure/scheduling/scheduler/runner.py:1-190]()`

---

## 4. Execution, Claim Leases & Fencing

To support multi-instance deployments (such as dual gateway replicas), the scheduler uses an atomic claim-and-fencing mechanism.

### Execution Flow & Lease Renewal
When a cron trigger fires, the runner attempts to claim the execution slot in the SQLite run store. 

```mermaid
graph TD
    subcode2["Code Entity Space"]
    Trigger["Cron Trigger Fire"] --> TryClaim["infrastructure/scheduling/scheduler/storage/run_store.py<br/>try_claim(task_id, fire_time)"]
    TryClaim -->|Claim Granted| StartRun["infrastructure/scheduling/scheduler/run_history.py<br/>record_run_started"]
    StartRun --> Renewer["infrastructure/scheduling/scheduler/claim_lease.py<br/>ClaimLeaseRenewer.hold()"]
    Renewer --> Deliver["infrastructure/scheduling/scheduler/executor.py<br/>_execute_claimed_task"]
    Deliver --> Complete["infrastructure/scheduling/scheduler/storage/run_store.py<br/>complete_run"]
    TryClaim -->|Already Claimed| Skip["Log & Skip Execution"]
```
*Figure 2: Execution Claim and Fencing Architecture.*

*   **`try_claim()`**: Atomically inserts or updates a task run record with a lease expiration time (`_CLAIM_LEASE_SECONDS`), returning an `ExecutionClaim` object containing an `owner_token` [infrastructure/scheduling/scheduler/storage/run_store.py:166-187]().
*   **`ClaimLeaseRenewer`**: Runs a background daemon thread that periodically extends the lease TTL for active runs, ensuring that long-running tasks do not lose their lock while executing [infrastructure/scheduling/scheduler/executor.py:106-107]() and `[infrastructure/scheduling/scheduler/claim_lease.py]`.

Sources: `[infrastructure/scheduling/scheduler/executor.py:59-115](), [infrastructure/scheduling/scheduler/storage/run_store.py:71-187]()`

---

## 5. Resync, Reload & Lifecycle Signals

The background runner dynamically monitors task store modifications without requiring process restarts. 

*   **`watch_and_reconcile()`**: Periodically polls or watches for changes in the underlying task definitions, synchronizing active APScheduler jobs with the current enabled task manifest [infrastructure/scheduling/scheduler/reload_signal.py:1-43]().
*   **Process Coordination**: The `GatewayController` can co-host the scheduler loop or delegate it to a dedicated background service based on the `OPENSRE_GATEWAY_HOST_SCHEDULER` configuration flag [gateway/core/lifecycle/controller.py:67-77]().

Sources: `[infrastructure/scheduling/scheduler/reload_signal.py:1-45](), [gateway/core/lifecycle/controller.py:67-140]()`

---

## 6. Cron Expression Parsing & Rate Limiting

Cron expressions are parsed and validated via `infrastructure/scheduling/scheduler/cron_expression.py`.

*   **Field Support**: Supports standard 5-field cron schedules (`minute hour day month day_of_week`) as well as 6-field precision cron expressions (prepending a seconds field, e.g., `*/30 * * * * *`) for sub-minute polling [tests/scheduler/test_runner.py:73-93]().
*   **Rate Limiting / Capping**: Functions such as `cap_cron_at_most_hourly` enforce safety bounds on scheduling frequencies to protect downstream LLM token budgets and messaging API rate limits.

Sources: `[surfaces/cli/commands/cron.py:27-28](), [tests/scheduler/test_runner.py:52-136]()`

---

# Page: Loops, Recurring Skills & Outcomes

# Loops, Recurring Skills & Outcomes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/release_paths.py](.github/ci/release_paths.py)
- [config/constants/scheduler.py](config/constants/scheduler.py)
- [core/agent_harness/prompts/loop_templates/__init__.py](core/agent_harness/prompts/loop_templates/__init__.py)
- [core/agent_harness/prompts/loop_templates/catalog.py](core/agent_harness/prompts/loop_templates/catalog.py)
- [core/agent_harness/prompts/loop_templates/code-scanning.md](core/agent_harness/prompts/loop_templates/code-scanning.md)
- [core/agent_harness/prompts/loop_templates/main-ci.md](core/agent_harness/prompts/loop_templates/main-ci.md)
- [core/agent_harness/prompts/loop_templates/merge-conflicts.md](core/agent_harness/prompts/loop_templates/merge-conflicts.md)
- [core/agent_harness/prompts/loop_templates/pr-ci.md](core/agent_harness/prompts/loop_templates/pr-ci.md)
- [core/agent_harness/session/pending_offer.py](core/agent_harness/session/pending_offer.py)
- [docs/platform/cron.mdx](docs/platform/cron.mdx)
- [infrastructure/scheduling/scheduler/previous_runs.py](infrastructure/scheduling/scheduler/previous_runs.py)
- [integrations/github/repair_outcomes.py](integrations/github/repair_outcomes.py)
- [integrations/github/tools/work_status.py](integrations/github/tools/work_status.py)
- [integrations/manual_loop_runner.py](integrations/manual_loop_runner.py)
- [integrations/scheduled_outcomes.py](integrations/scheduled_outcomes.py)
- [tests/core/agent_harness/prompts/skills/test_schedule.py](tests/core/agent_harness/prompts/skills/test_schedule.py)
- [tests/core/agent_harness/prompts/test_loop_templates.py](tests/core/agent_harness/prompts/test_loop_templates.py)
- [tests/core/agent_harness/session/test_pending_offer.py](tests/core/agent_harness/session/test_pending_offer.py)
- [tests/github_ci/test_release_safety.py](tests/github_ci/test_release_safety.py)
- [tests/integrations/test_manual_loop_runner.py](tests/integrations/test_manual_loop_runner.py)
- [tests/integrations/test_scheduled_skill_runner.py](tests/integrations/test_scheduled_skill_runner.py)
- [tests/scheduler/test_loops.py](tests/scheduler/test_loops.py)
- [tests/scheduler/test_previous_runs.py](tests/scheduler/test_previous_runs.py)
- [tests/scheduler/test_recurring_skill_acceptance.py](tests/scheduler/test_recurring_skill_acceptance.py)
- [tests/scheduler/test_work_outcomes.py](tests/scheduler/test_work_outcomes.py)
- [tests/tools/test_github_workflow_tools.py](tests/tools/test_github_workflow_tools.py)
- [tools/interactive_shell/actions/propose_scheduled_delivery.py](tools/interactive_shell/actions/propose_scheduled_delivery.py)

</details>



## Purpose and Scope

This page details the scheduling loops, recurring agent skills, outcome validation mechanisms, and template subsystems within OpenSRE. It covers how headless prompts are constructed and executed via `integrations/manual_loop_runner.py` [integrations/manual_loop_runner.py:1-42](), how standardized loop templates (`pr-ci`, `main-ci`, `code-scanning`, `merge-conflicts`) are parsed and executed [core/agent_harness/prompts/loop_templates/code-scanning.md:1-12](), how structured tool outcomes are tracked using `ScheduledOutcomes` [integrations/scheduled_outcomes.py:20-60]() and translated into repair workflows via `repair_outcomes.py` [integrations/github/repair_outcomes.py:1-53](), how interactive sessions propose automated schedules via `PendingScheduleOffer` [core/agent_harness/session/pending_offer.py:20-48](), and how historical run telemetry and carry-forward notes preserve state across execution ticks.

Sources:
- `integrations/manual_loop_runner.py` [integrations/manual_loop_runner.py:1-42]()
- `core/agent_harness/prompts/loop_templates/code-scanning.md` [core/agent_harness/prompts/loop_templates/code-scanning.md:1-12]()
- `integrations/scheduled_outcomes.py` [integrations/scheduled_outcomes.py:20-60]()
- `integrations/github/repair_outcomes.py` [integrations/github/repair_outcomes.py:1-53]()
- `core/agent_harness/session/pending_offer.py` [core/agent_harness/session/pending_offer.py:20-48]()

---

## Manual Loop Runner & Headless Execution

The manual loop runner provides a specialized execution bridge for cron-driven tasks that require either data-only report compilation or headless agent actions. Defined in `integrations/manual_loop_runner.py` [integrations/manual_loop_runner.py:1-42](), the module maps report builders (such as GitHub CI reliability metrics and repair supervisors) or runs autonomous agent loops against defined targets.

```mermaid
graph TD
    subgraph "Natural Language & Scheduler Space"
        A["Cron Trigger / Task Payload"] --> B["build_manual_loop_prompt()"]
    end
    subgraph "Code Entity Space"
        B --> C{"loop_is_stateless()?"}
        C -- "True" --> D["_STATELESS_AGENT_LOOP_INSTRUCTIONS"]
        C -- "False" --> E["_AGENT_LOOP_INSTRUCTIONS or _MANUAL_LOOP_INSTRUCTIONS"]
        D --> F["AgentSession.run_headless_turn()"]
        E --> F
        F --> G["ScheduledOutcomes.report()"]
    end
    
    style A fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px
    style G fill:#fff,stroke:#000,stroke-width:2px
```

Key functions in `integrations/manual_loop_runner.py`:
- `loop_is_stateless(payload)`: Evaluates whether an agent loop runs without historical memory or prior run context [integrations/manual_loop_runner.py:111-117]().
- `build_manual_loop_prompt(payload, *, previous_runs)`: Assembles the prompt envelope combining instructions, bound target repositories (`owner`, `repo`, `pr_number`, `branch`), previous run histories, and the task definition or skill recipe [integrations/manual_loop_runner.py:119-146]().
- `REPORT_BUILDERS`: A registry mapping report keys to execution callables like `integrations.github.tools.ci_analytics.loop:build_report` [integrations/manual_loop_runner.py:38-41]().

Sources:
- `integrations/manual_loop_runner.py` [integrations/manual_loop_runner.py:1-146]()

---

## Loop Templates

OpenSRE packages pre-configured loop definitions under `core/agent_harness/prompts/loop_templates/`. These markdown templates use YAML frontmatter to define schedule cadences, agent operational modes, and prompt directives.

Common loop templates include:
- `pr-ci.md`: Targets pull-request CI failures, invoking automated patch and verification cycles.
- `main-ci.md`: Monitors main branch build stability and regression states.
- `code-scanning.md`: Focuses on open code quality alerting, invoking `fix_github_security_alert` with `quality_only: true` [core/agent_harness/prompts/loop_templates/code-scanning.md:1-12]().
- `merge-conflicts.md`: Automatically identifies and repairs merge conflicts across active repository pull requests.

Each template is cataloged by `core/agent_harness/prompts/loop_templates/catalog.py` and instantiated into scheduled tasks via the CLI or gateway controllers.

Sources:
- `core/agent_harness/prompts/loop_templates/code-scanning.md` [core/agent_harness/prompts/loop_templates/code-scanning.md:1-12]()

---

## Scheduled Outcomes & Repair Outcomes

To prevent flaky runs, false positives, or unhandled exceptions from breaking automated loops, OpenSRE decouples raw model prose from execution health using structured `WorkOutcome` models.

```mermaid
graph TD
    subgraph "Execution & Observation Space"
        A["ToolExecutionRequest"] --> B["ToolExecutionResult"]
        B --> C["ScheduledOutcomes.observe()"]
    end
    subgraph "Outcome Translation Space"
        C --> D["attach_repair_outcome()"]
        D --> E["WorkOutcome (SUCCEEDED / NOOP / BLOCKED / FAILED)"]
        E --> F["ScheduledOutcomes.report()"]
    end
    
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px
```

- `ScheduledOutcomes`: Tracks tool execution results in `integrations/scheduled_outcomes.py` [integrations/scheduled_outcomes.py:20-40](), aggregating operation outcomes and determining terminal states (such as `WorkStatus.NOOP`, `WorkStatus.SUCCEEDED`, or `WorkStatus.BLOCKED`).
- `attach_repair_outcome`: Translates raw error kinds from GitHub operations (e.g., `pr_not_open`, `unsupported_pr_branch`, `merge_decision_required`) into structured `WorkOutcome` payloads [integrations/github/repair_outcomes.py:56-116](). Non-retryable error kinds defined in `config/constants/scheduler.py` automatically pause bound schedules to prevent infinite retry loops [config/constants/scheduler.py:33-35]().

Sources:
- `integrations/scheduled_outcomes.py` [integrations/scheduled_outcomes.py:1-139]()
- `integrations/github/repair_outcomes.py` [integrations/github/repair_outcomes.py:1-116]()
- `config/constants/scheduler.py` [config/constants/scheduler.py:1-57]()

---

## Pending Offers & Propose Scheduled Delivery

Interactive chat sessions can propose recurring schedules dynamically based on diagnostic conversations. When an agent suggests setting up a periodic check or report, it invokes `propose_scheduled_delivery` [core/agent_harness/session/pending_offer.py:101-141]().

- `PendingScheduleOffer`: Encapsulates parameters such as task kind (`recurring_skill` or `manual_loop`), skill name, cron expression, timezone, provider, channel chat ID, and skill-specific inputs [core/agent_harness/session/pending_offer.py:20-48]().
- Affirmative responses (`yes`) expand directly into structured `/cron add` commands without requiring fragile NLP parsing of preceding messages [core/agent_harness/session/pending_offer.py:157-181]().

Sources:
- `core/agent_harness/session/pending_offer.py` [core/agent_harness/session/pending_offer.py:1-203]()
- `tools/interactive_shell/actions/propose_scheduled_delivery.py` [tools/interactive_shell/actions/propose_scheduled_delivery.py:1-1]()

---

## Previous Runs & State Carrying

Background loops maintain continuity across ticks via historical run records and carry-forward notes.

- `PREVIOUS_RUNS_HEADER`: Prepends historical execution summaries into non-stateless prompt loops so agents can evaluate past progress [infrastructure/scheduling/scheduler/previous_runs.py:1-1]() [tests/tests/README.md]() (or related files).
- `CARRY_NOTE_MARKER`: Allows an agent turn to leave instructions for its subsequent execution by appending `NOTE FOR NEXT RUN: <text>` to its reply [integrations/manual_loop_runner.py:46-59](). The scheduler extracts this note, stores it with the run record, and strips it from the external channel delivery.

Sources:
- `integrations/manual_loop_runner.py` [integrations/manual_loop_runner.py:45-73]()
- `infrastructure/scheduling/scheduler/previous_runs.py` [infrastructure/scheduling/scheduler/previous_runs.py:1-1]()

---

## Specialized Loops & Cron Kinds

OpenSRE supports various task kinds scheduled via the CLI (`opensre cron add`) or gateway daemons [docs/platform/cron.mdx:1-131]()`:
- `github_pr_sweep`: Performs organization- or repository-wide sweeps of pull requests for merge conflicts or stalled checks.
- `recurring_skill`: Executes version-pinned workflow cards (e.g., `reporting-github-ci-failures` or `delivering-morning-briefings`) on defined cron intervals [docs/platform/cron.mdx:45-53]().
- Sentry morning digest and PostHog metric reporting loops: Deliver scheduled analytical summaries to connected messaging adapters (Slack, Telegram, Discord, Rocket.Chat) or the interactive shell [docs/platform/cron.mdx:1-12]().

Sources:
- `docs/platform/cron.mdx` [docs/platform/cron.mdx:1-131]()

---

# Page: Gateway & Hosted Service

# Gateway & Hosted Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/paths.py](config/constants/paths.py)
- [config/constants/tenancy.py](config/constants/tenancy.py)
- [core/agent_harness/AGENTS.md](core/agent_harness/AGENTS.md)
- [gateway/AGENTS.md](gateway/AGENTS.md)
- [gateway/README.md](gateway/README.md)
- [gateway/core/AGENTS.md](gateway/core/AGENTS.md)
- [gateway/core/lifecycle/controller.py](gateway/core/lifecycle/controller.py)
- [gateway/startup.py](gateway/startup.py)
- [gateway/tests/conftest.py](gateway/tests/conftest.py)
- [gateway/tests/main/test_agent_life_cycle.py](gateway/tests/main/test_agent_life_cycle.py)
- [gateway/tests/runtime/concurrency_limited_handler.py](gateway/tests/runtime/concurrency_limited_handler.py)
- [gateway/tests/runtime/test_controller.py](gateway/tests/runtime/test_controller.py)
- [gateway/tests/runtime/test_credential_hydration.py](gateway/tests/runtime/test_credential_hydration.py)
- [gateway/tests/runtime/test_slash_routing.py](gateway/tests/runtime/test_slash_routing.py)
- [gateway/tests/runtime/test_startup_surfaces.py](gateway/tests/runtime/test_startup_surfaces.py)
- [gateway/tests/runtime/test_transport_registry.py](gateway/tests/runtime/test_transport_registry.py)
- [gateway/tests/test_main.py](gateway/tests/test_main.py)
- [gateway/tests/test_package_borders.py](gateway/tests/test_package_borders.py)
- [gateway/tests/web/test_webapp.py](gateway/tests/web/test_webapp.py)
- [gateway/transports/AGENTS.md](gateway/transports/AGENTS.md)
- [gateway/transports/startup.py](gateway/transports/startup.py)
- [gateway/web/AGENTS.md](gateway/web/AGENTS.md)
- [gateway/web/webapp.py](gateway/web/webapp.py)
- [infrastructure/scheduling/scheduler/claim_lease.py](infrastructure/scheduling/scheduler/claim_lease.py)
- [tests/config/test_context_home.py](tests/config/test_context_home.py)
- [tests/config/test_opensre_home.py](tests/config/test_opensre_home.py)
- [tests/core/agent/orchestration/cross_surface_parity_harness.py](tests/core/agent/orchestration/cross_surface_parity_harness.py)
- [tests/core/agent/orchestration/test_cross_surface_components.py](tests/core/agent/orchestration/test_cross_surface_components.py)
- [tests/scheduler/test_claim_lease.py](tests/scheduler/test_claim_lease.py)

</details>



OpenSRE operates as a persistent, hosted messaging service capable of responding to real-time alerts and user queries across multiple chat platforms. While the CLI provides one-shot investigations, the **Gateway** (`gateway/`) is the always-on process that manages long-lived agent sessions, handles inbound message routing, processes remote prompts, and coordinates billing and background tasks [gateway/README.md:1-10]().

**Gateway Subsystem Composition Root & Surfaces**
```mermaid
graph TD
    subgraph "Process Composition [gateway/core/lifecycle/]"
        GC["GatewayController"]
        HYD["GatewayCredentialHydrator"]
    end

    subgraph "Surface Startup [gateway/]"
        ST["startup.py:start_gateway"]
        WEB["web/webapp.py:app"]
        TRN["transports/startup.py:start_transports"]
    end

    subgraph "Turn Infrastructure [infrastructure/turn_host/]"
        TR["TurnRunner"]
        CG["TurnConcurrencyGate"]
    end

    GC --> HYD
    GC --> ST
    ST --> WEB
    ST --> TRN
    TRN --> TR
    WEB --> TR
    TR --> CG
```
**Sources:** [gateway/core/lifecycle/controller.py:79-106](), [gateway/startup.py:76-110](), [gateway/AGENTS.md:31-40]()

---

## 8.1. Gateway Architecture & Lifecycle

The `GatewayController` serves as the primary composition root for the hosted process [gateway/core/lifecycle/controller.py:79-80](). It handles credential hydration (`GatewayCredentialHydrator`), shared process initialization via `configure_process(GATEWAY_PROFILE)`, signal registration (`SIGINT`, `SIGTERM`), and supervisory control [gateway/core/lifecycle/controller.py:110-151](). 

The controller instantiates the `TurnRunner`, which processes incoming chat interactions, enforces concurrency limits via `TurnConcurrencyGate`, and routes execution through middleware layers (approvals, inbound decisions) [gateway/core/lifecycle/controller.py:125-131](), [gateway/AGENTS.md:18-40](). Session persistence and resolution are managed via `core/storage/session/resolver.py` [gateway/AGENTS.md:80-81]().

For details on the composition root, startup and transport registry, session agent pool and resolver, `TurnRunner`, concurrency capacity slots, middleware, storage, credential hydration, and cross-surface parity harness, see **[Gateway Architecture & Lifecycle](#8.1)**.

**Sources:** [gateway/core/lifecycle/controller.py:79-151](), [gateway/AGENTS.md:31-61](), [gateway/startup.py:76-110]()

---

## 8.2. Messaging Transports & Delivery

OpenSRE supports isolated inbound and outbound messaging chat transports under `gateway/transports/` [gateway/AGENTS.md:73-77](). Each transport manages its own lifecycle settings, inbound workers, and security validation:
- **Slack**: Supports Socket Mode (default via `SLACK_APP_TOKEN` and `SLACK_BOT_TOKEN`) and Events API HTTP (via `SLACK_SIGNING_SECRET`), handling thread history, dispatchers, and turn outputs [gateway/README.md:1-5](), [gateway/AGENTS.md:23-23]().
- **Telegram**: Uses long-polling (`start_telegram_worker`), background security checks, session rotation, and automated alarms [gateway/AGENTS.md:22-22]().
- **Discord & Buzz**: Connect via Gateway WebSocket and relay polling respectively [gateway/README.md:1-5](), [gateway/AGENTS.md:24-25]().

For details on individual transport workers, inbound security, session rotation, thread history, and outbound delivery formatting limits, see **[Messaging Transports & Delivery](#8.2)**.

**Sources:** [gateway/README.md:1-10](), [gateway/AGENTS.md:22-26](), [gateway/transports/startup.py:1-40]()

---

## 8.3. Prompt Intake & Hosted Gateway Client

The gateway exposes a remote prompt pipeline through FastAPI prompt routes (`gateway/web/prompt_routes.py`), enabling asynchronous job execution via `PromptQueue` and `PromptWorker` threads [gateway/startup.py:112-126](), [gateway/web/webapp.py:59-59](). Unattended sessions are queued and processed against process turn slots, allowing remote clients to interact with hosted gateway services using the client-side `HostedGatewayClient` toolkit (`ask`, `check`, `start`, `stop`) [gateway/startup.py:112-126]().

**Hosted Gateway Runtime & Turn Intake Pipeline**
```mermaid
graph TD
    subgraph "FastAPI Web Surface [gateway/web/]"
        PR["prompt_routes.py"]
        WA["webapp.py:app"]
    end

    subgraph "Prompt Intake Pipeline [gateway/core/prompt_intake/]"
        Q["PromptQueue"]
        W["PromptWorker"]
        S["JsonlPromptJobStore"]
    end

    subgraph "Turn Execution [infrastructure/turn_host/]"
        PTR["PromptTurnRunner"]
    end

    WA --> PR
    PR --> Q
    Q --> S
    W --> Q
    W --> PTR
```
**Sources:** [gateway/startup.py:112-126](), [gateway/web/webapp.py:52-60]()

For details on the `/v1/prompt` FastAPI routes, `PromptQueue` mechanics, `PromptWorker` thread pools, unattended sessions, and client tool wrappers, see **[Prompt Intake & Hosted Gateway Client](#8.3)**.

**Sources:** [gateway/startup.py:112-126](), [gateway/web/webapp.py:52-60]()

---

## 8.4. Billing, Credits & Admission Control

Hosted LLM turn execution is regulated by `gateway/core/billing/`, which handles API credits, turn metering (`admit_metered_turn`), and concurrency gating [gateway/core/lifecycle/controller.py:34-34](). The subsystem integrates credit balance tracking, billable turn constants, and webapp alert intakes (`POST /alerts`) to manage resource access and account quotas [gateway/web/webapp.py:4-4]().

For details on the credits client, turn metering, hosted LLM admission checks, concurrency gates, account credits, billing constants, and webapp alerts intake, see **[Billing, Credits & Admission Control](#8.4)**.

**Sources:** [gateway/core/billing/turn_metering.py:1-40](), [gateway/core/lifecycle/controller.py:34-34](), [gateway/web/webapp.py:1-8]()

---

# Page: Gateway Architecture & Lifecycle

# Gateway Architecture & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/paths.py](config/constants/paths.py)
- [config/constants/tenancy.py](config/constants/tenancy.py)
- [core/agent_harness/AGENTS.md](core/agent_harness/AGENTS.md)
- [gateway/AGENTS.md](gateway/AGENTS.md)
- [gateway/README.md](gateway/README.md)
- [gateway/core/AGENTS.md](gateway/core/AGENTS.md)
- [gateway/core/lifecycle/controller.py](gateway/core/lifecycle/controller.py)
- [gateway/startup.py](gateway/startup.py)
- [gateway/tests/conftest.py](gateway/tests/conftest.py)
- [gateway/tests/main/test_agent_life_cycle.py](gateway/tests/main/test_agent_life_cycle.py)
- [gateway/tests/runtime/concurrency_limited_handler.py](gateway/tests/runtime/concurrency_limited_handler.py)
- [gateway/tests/runtime/test_controller.py](gateway/tests/runtime/test_controller.py)
- [gateway/tests/runtime/test_credential_hydration.py](gateway/tests/runtime/test_credential_hydration.py)
- [gateway/tests/runtime/test_slash_routing.py](gateway/tests/runtime/test_slash_routing.py)
- [gateway/tests/runtime/test_startup_surfaces.py](gateway/tests/runtime/test_startup_surfaces.py)
- [gateway/tests/runtime/test_transport_registry.py](gateway/tests/runtime/test_transport_registry.py)
- [gateway/tests/runtime/test_turn_runner.py](gateway/tests/runtime/test_turn_runner.py)
- [gateway/tests/test_main.py](gateway/tests/test_main.py)
- [gateway/tests/test_package_borders.py](gateway/tests/test_package_borders.py)
- [gateway/tests/web/test_webapp.py](gateway/tests/web/test_webapp.py)
- [gateway/transports/AGENTS.md](gateway/transports/AGENTS.md)
- [gateway/transports/startup.py](gateway/transports/startup.py)
- [gateway/web/AGENTS.md](gateway/web/AGENTS.md)
- [gateway/web/webapp.py](gateway/web/webapp.py)
- [infrastructure/process/turn_capacity/__init__.py](infrastructure/process/turn_capacity/__init__.py)
- [infrastructure/process/turn_capacity/slots.py](infrastructure/process/turn_capacity/slots.py)
- [infrastructure/scheduling/scheduler/claim_lease.py](infrastructure/scheduling/scheduler/claim_lease.py)
- [infrastructure/turn_host/turn_runner.py](infrastructure/turn_host/turn_runner.py)
- [tests/config/test_context_home.py](tests/config/test_context_home.py)
- [tests/config/test_opensre_home.py](tests/config/test_opensre_home.py)
- [tests/core/agent/orchestration/cross_surface_parity_harness.py](tests/core/agent/orchestration/cross_surface_parity_harness.py)
- [tests/core/agent/orchestration/test_cross_surface_components.py](tests/core/agent/orchestration/test_cross_surface_components.py)
- [tests/scheduler/test_claim_lease.py](tests/scheduler/test_claim_lease.py)

</details>



## Purpose and Scope

This wiki page covers the architecture, startup lifecycle, composition root, transport registry, session management, turn runner orchestration, concurrency controls, middleware, credential hydration, storage tenancy, and cross-surface parity harness of the OpenSRE Gateway (`gateway/`). The gateway is a long-lived process connecting external messaging surfaces (Slack, Telegram, Discord, Buzz) and remote API prompt clients to the core OpenSRE agent runtime.

Sources: [gateway/README.md:1-12](), [gateway/AGENTS.md:1-25]()

---

## GatewayController Composition Root & Startup Sequence

The gateway process is owned by `GatewayController` defined in `gateway/core/lifecycle/controller.py`. It acts as the composition root, initializing structured logging, setting up credential hydration watchers, configuring the shared process runtime profile (`GATEWAY_PROFILE`), establishing turn concurrency gates, and starting chat transports and web surfaces together [gateway/core/lifecycle/controller.py:80-150]().

### Startup Flow
1. **Logging & Readiness**: Initializes `configure_logging()` and resets the process readiness flag via `set_ready(False)` [gateway/core/lifecycle/controller.py:114-115]().
2. **Credential Hydration**: Loads and watches credentials via `_load_credentials` and `_start_credential_refresh_watcher` [gateway/core/lifecycle/controller.py:116-117]().
3. **Process Boot**: Invokes `configure_process(GATEWAY_PROFILE, logger=logger)` from `bootstrap.process` [gateway/core/lifecycle/controller.py:118]().
4. **TurnRunner Composition**: Instantiates a single shared `TurnRunner` instance equipped with the process turn concurrency gate (`TurnConcurrencyGate`), admission checking (`admit_metered_turn`), and chat agent build configuration (`chat_agent_build_config`) [gateway/core/lifecycle/controller.py:125-131]().
5. **Surface & Scheduler Boot**: Calls `start_surfaces` (`gateway.startup.start_gateway`) and conditionally starts the APScheduler-based task runner if `_gateway_hosts_scheduler()` is enabled [gateway/core/lifecycle/controller.py:133-138]().
6. **Readiness & Signals**: Publishes status, logs `[gateway] ready`, sets `set_ready(True)`, and hooks `SIGINT`/`SIGTERM` for graceful shutdown [gateway/core/lifecycle/controller.py:139-147]().

**Gateway Composition Root & Startup Sequence**
```mermaid
graph TD
    subgraph "Process Entry Space"
        GE["surfaces/gateway_entry.py"]
    end

    subgraph "Composition Root Space (gateway/core/lifecycle/controller.py)"
        GC["GatewayController.start_gateway()"]
        CP["bootstrap.process.configure_process(GATEWAY_PROFILE)"]
        TR["infrastructure.turn_host.turn_runner.TurnRunner"]
    end

    subgraph "Surfaces & Transports Space (gateway/startup.py)"
        SG["gateway_startup.start_gateway()"]
        WS["gateway.web.webapp (FastAPI app)"]
        TS["gateway.transports.startup.start_transports()"]
    end

    GE -->|invokes| GC
    GC -->|calls| CP
    GC -->|composes| TR
    GC -->|delegates to| SG
    SG -->|starts| WS
    SG -->|starts| TS
```
Sources: [gateway/core/lifecycle/controller.py:80-150](), [gateway/startup.py:76-110]()

---

## Startup and Transport Registry

Chat transports and web components are orchestrated through `gateway/startup.py` (`start_gateway` / `StartedGateway`) [gateway/startup.py:50-110](). Individual chat integrations are registered in `gateway/transports/startup.py` and enumerated by `gateway.transports.names.TransportName` [gateway/startup.py:32-37]().

* **Chat Workers**: Each transport (`telegram`, `slack`, `discord`, `buzz`) manages its own inbound client (e.g., Telegram long polling, Slack Socket Mode, Discord Gateway WebSocket). Missing chat credentials skip specific transports with a `not configured` status, while runtime failures record `failed` without halting other transports [gateway/startup.py:82-97]().
* **Web Server**: FastAPI application (`gateway/web/webapp.py`) serving health probes (`/`, `/health`, `/ok`, `/healthz`, `/readyz`) and alert intakes (`POST /alerts`), alongside remote prompt intake routes (`POST /v1/prompt...`) managed by `PromptQueue` and `PromptWorker` [gateway/web/webapp.py:1-60](), [gateway/startup.py:112-126]().

**Transport Registry Architecture**
```mermaid
graph LR
    subgraph "Composer (gateway/startup.py)"
        SG["start_gateway()"]
        SW["start_web_server()"]
        ST["start_transports()"]
    end

    subgraph "Transport Registry (gateway/transports/startup.py)"
        TN["TransportName enum"]
        TH["TransportHandle"]
    end

    subgraph "Peer Transports"
        TEL["Telegram (telegram/startup.py)"]
        SLK["Slack (slack/startup.py)"]
        DIS["Discord (discord/startup.py)"]
        BUZ["Buzz (buzz/startup.py)"]
    end

    SG --> SW
    SG --> ST
    ST --> TN
    ST --> TH
    TH --> TEL
    TH --> SLK
    TH --> DIS
    TH --> BUZ
```
Sources: [gateway/startup.py:32-110](), [gateway/transports/startup.py:1-40]()

---

## Session Agent Pool, Resolver, & Credential Hydration

Agents in the gateway are constructed via `DefaultHeadlessBuild` and managed using per-conversation session resolution [gateway/AGENTS.md:80-85]().

* **Session Resolver**: Located in `core/storage/session/resolver.py`, it resolves per-conversation session bindings keyed by platform and user ID, delegating create, resolve, and rotate operations to `SessionManager` [gateway/AGENTS.md:80-81]().
* **Session Agent Pool**: Constructed sessions maintain stable agent references, while transport output sinks are dynamically bound each turn using `BindableOutput` to target the specific messaging thread [gateway/tests/main/test_agent_life_cycle.py:163-168](). Capability policies (`apply_capability_policy`) are applied per turn [core/agent_harness/AGENTS.md:50]().
* **Credential Hydration**: `GatewayCredentialHydrator` (`gateway/core/lifecycle/credential_hydration.py`) resolves and watches runtime secrets, syncing environment configurations and integration stores [gateway/core/lifecycle/controller.py:37-41]().

**Session & Agent Resolution Flow**
```mermaid
sequenceDiagram
    participant Ch as Chat Transport
    participant Res as SessionResolver (core/storage/session/resolver.py)
    participant TR as TurnRunner
    participant Agent as HeadlessAgent (DefaultHeadlessBuild)
    participant Sink as BindableOutput

    Ch->>Res: Inbound message (platform_id, user_id)
    Res-->>TR: Resolved SessionCore
    TR->>Agent: agent.handle(text, TurnBinding)
    Agent->>Sink: Rebind transport output sink
    Agent->>Agent: Execute ReAct turn & tools
    Agent-->>Ch: Finalized response text
```
Sources: [gateway/AGENTS.md:80-85](), [gateway/tests/main/test_agent_life_cycle.py:150-170](), [core/agent_harness/AGENTS.md:40-50]()

---

## TurnRunner, Turn Capacity Slots, & Middleware

The `TurnRunner` (`infrastructure/turn_host/turn_runner.py`) handles execution for all inbound chat messages and channel events.

* **Admission Control & Capacity Slots**: Before processing a turn, `TurnRunner` invokes `admit_metered_turn` and respects the process turn capacity gate (`TurnConcurrencyGate`), which limits concurrent parallel turns across chats based on sizing profiles (`TELEGRAM_GATEWAY_MAX_CONCURRENT`) [gateway/README.md:125](), [gateway/core/lifecycle/controller.py:34-131]().
* **Turn Middleware**: Middleware components (`gateway/core/middleware/`) handle policy enforcement, inbound decision verification, user approvals, turn locking (`session_execution_lock`), and stop gates [gateway/AGENTS.md:18]().
* **Action Tool Resolution**: Action tools are resolved dynamically per turn from each session's live integration view, ensuring platform-specific capabilities (like Slack messaging tools) are correctly exposed [gateway/tests/runtime/test_turn_runner.py:73-120]().

**Turn Execution Pipeline**
```mermaid
graph TD
    subgraph "Inbound Request"
        MSG["Chat Message / Transport Inbound"]
    end

    subgraph "TurnRunner & Concurrency (infrastructure/turn_host/turn_runner.py)"
        GATE["TurnConcurrencyGate (Process Limit)"]
        ADMIT["admit_metered_turn() (Billing & Credits)"]
        LOCK["session_execution_lock"]
    end

    subgraph "Execution & Middleware (gateway/core/middleware/)"
        MW["Inbound Decision & Approvals Middleware"]
        AGENT["HeadlessAgent.handle()"]
    end

    MSG --> GATE
    GATE --> ADMIT
    ADMIT --> LOCK
    LOCK --> MW
    MW --> AGENT
```
Sources: [gateway/README.md:125](), [gateway/core/lifecycle/controller.py:34-131](), [gateway/tests/runtime/test_turn_runner.py:73-120]()

---

## Storage & Path Tenancy

Persistence across gateway sessions and background tasks relies on durable file stores and PostgreSQL integration repositories [gateway/AGENTS.md:82-85]().

* **Storage Core**: `gateway/core/storage/` provides access via `open_database()`, returning a migrated `PostgresDatabase` instance (or falling back if `DATABASE_URL` is absent) [gateway/AGENTS.md:82-85]().
* **Path Resolution & Tenancy**: `config/constants/paths.py` defines filesystem roots such as `opensre_home()` and `deployment_home()`. In multi-tenant environments, `OPENSRE_CONTEXT_ROOT` enforces strict org chrooting (`ContextRootOwnerMismatchError`) to prevent cross-organization data leakage [config/constants/paths.py:49-130]().

**Storage & Tenancy Resolution**
```mermaid
graph LR
    subgraph "Path & Tenancy (config/constants/paths.py)"
        OH["opensre_home()"]
        DH["deployment_home()"]
        CR["OPENSRE_CONTEXT_ROOT (Org Chroot)"]
    end

    subgraph "Storage Core (gateway/core/storage/)"
        DB["open_postgres_database()"]
        JSONL["JsonlPromptJobStore"]
    end

    OH --> CR
    DH --> CR
    CR -->|Tenancy Isolation| DB
    CR -->|Job Persist| JSONL
```
Sources: [config/constants/paths.py:49-170](), [gateway/AGENTS.md:82-85](), [gateway/startup.py:122-135]()

---

## Cross-Surface Parity Harness & Headless Routing

OpenSRE guarantees behavior parity across surfaces (interactive shell, CLI, and gateway) via shared agent harnesses and test harnesses [gateway/AGENTS.md:84-88]().

* **Headless Slash Routing**: Headless chat surfaces parse slash commands (e.g., `/status`, `/investigate`) via the `slash_invoke` tool and `headless_slash_ports`, returning text summaries instead of interactive Rich terminal widgets [gateway/tests/runtime/test_slash_routing.py:37-70](). Destructive TTY commands like `/onboard` or `/integrations setup` return safe headless guidance rather than blocking execution [gateway/tests/runtime/test_slash_routing.py:52-100]().
* **Cross-Surface Parity Harness**: Tests utilize `RecordingTurnOutput` to verify that turn orchestration and responses remain identical across CLI and messaging channels [tests/core/agent/orchestration/cross_surface_parity_harness.py:10-48]().

**Cross-Surface Parity & Routing**
```mermaid
graph TD
    subgraph "Input Surfaces"
        CLI["CLI Ask"]
        REPL["Interactive Shell REPL"]
        GW["Gateway Chat (Telegram/Slack)"]
    end

    subgraph "Shared Execution Core"
        TR["TurnRunner & HeadlessAgent"]
        SLASH["slash_invoke Tool & headless_slash_ports"]
    end

    subgraph "Output Sinks"
        RICH["Rich Terminal UI"]
        REC["RecordingTurnOutput (Parity Harness)"]
        SINK["BindableOutput (Chat Sink)"]
    end

    CLI --> TR
    REPL --> TR
    GW --> TR
    TR --> SLASH
    TR --> RICH
    TR --> REC
    TR --> SINK
```
Sources: [gateway/tests/runtime/test_slash_routing.py:37-180](), [tests/core/agent/orchestration/cross_surface_parity_harness.py:10-48]()

---

# Page: Messaging Transports & Delivery

# Messaging Transports & Delivery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/local_insights.py](config/constants/local_insights.py)
- [core/__init__.py](core/__init__.py)
- [core/agent_harness/turns/skill_value.py](core/agent_harness/turns/skill_value.py)
- [gateway/core/middleware/approvals.py](gateway/core/middleware/approvals.py)
- [gateway/core/middleware/inbound_decision.py](gateway/core/middleware/inbound_decision.py)
- [gateway/core/session/thread_history.py](gateway/core/session/thread_history.py)
- [gateway/core/storage/session/resolver.py](gateway/core/storage/session/resolver.py)
- [gateway/tests/runtime/test_approval_broker_close.py](gateway/tests/runtime/test_approval_broker_close.py)
- [gateway/tests/slack/test_channel_intro.py](gateway/tests/slack/test_channel_intro.py)
- [gateway/tests/slack/test_client.py](gateway/tests/slack/test_client.py)
- [gateway/tests/slack/test_dispatcher.py](gateway/tests/slack/test_dispatcher.py)
- [gateway/tests/slack/test_thread_history.py](gateway/tests/slack/test_thread_history.py)
- [gateway/tests/slack/test_turn_output.py](gateway/tests/slack/test_turn_output.py)
- [gateway/tests/telegram/test_authorize.py](gateway/tests/telegram/test_authorize.py)
- [gateway/tests/telegram/test_background.py](gateway/tests/telegram/test_background.py)
- [gateway/tests/telegram/test_get_gateway_settings.py](gateway/tests/telegram/test_get_gateway_settings.py)
- [gateway/tests/telegram/test_telegram_client.py](gateway/tests/telegram/test_telegram_client.py)
- [gateway/tests/telegram/test_telegram_poller.py](gateway/tests/telegram/test_telegram_poller.py)
- [gateway/tests/test_harness_api_border.py](gateway/tests/test_harness_api_border.py)
- [gateway/tests/test_transport_contract.py](gateway/tests/test_transport_contract.py)
- [gateway/transports/buzz/inbound_handler.py](gateway/transports/buzz/inbound_handler.py)
- [gateway/transports/buzz/session_rotation.py](gateway/transports/buzz/session_rotation.py)
- [gateway/transports/discord/dispatcher.py](gateway/transports/discord/dispatcher.py)
- [gateway/transports/discord/thread_history.py](gateway/transports/discord/thread_history.py)
- [gateway/transports/slack/client.py](gateway/transports/slack/client.py)
- [gateway/transports/slack/delivery/channel_intro.py](gateway/transports/slack/delivery/channel_intro.py)
- [gateway/transports/slack/delivery/turn_output.py](gateway/transports/slack/delivery/turn_output.py)
- [gateway/transports/slack/processing/dispatcher.py](gateway/transports/slack/processing/dispatcher.py)
- [gateway/transports/slack/processing/thread_history.py](gateway/transports/slack/processing/thread_history.py)
- [gateway/transports/slack/settings.py](gateway/transports/slack/settings.py)
- [gateway/transports/telegram/background.py](gateway/transports/telegram/background.py)
- [gateway/transports/telegram/inbound_handler.py](gateway/transports/telegram/inbound_handler.py)
- [gateway/transports/telegram/inbound_security.py](gateway/transports/telegram/inbound_security.py)
- [gateway/transports/telegram/poller/client.py](gateway/transports/telegram/poller/client.py)
- [gateway/transports/telegram/poller/poller.py](gateway/transports/telegram/poller/poller.py)
- [gateway/transports/telegram/session_rotation.py](gateway/transports/telegram/session_rotation.py)
- [gateway/transports/telegram/settings.py](gateway/transports/telegram/settings.py)
- [integrations/buzz/tools/buzz_send_message_tool/tool.py](integrations/buzz/tools/buzz_send_message_tool/tool.py)
- [integrations/rocketchat/delivery.py](integrations/rocketchat/delivery.py)
- [integrations/rocketchat/tools/rocketchat_send_message_tool/tool.py](integrations/rocketchat/tools/rocketchat_send_message_tool/tool.py)
- [integrations/rocketchat/verifier.py](integrations/rocketchat/verifier.py)
- [integrations/slack/scheduled_delivery.py](integrations/slack/scheduled_delivery.py)
- [integrations/slack/tools/slack_reply_message_tool/tool.py](integrations/slack/tools/slack_reply_message_tool/tool.py)
- [integrations/slack/tools/slack_send_message_tool/tool.py](integrations/slack/tools/slack_send_message_tool/tool.py)
- [integrations/telegram/tools/telegram_send_message_tool/tool.py](integrations/telegram/tools/telegram_send_message_tool/tool.py)
- [integrations/telegram/verifier.py](integrations/telegram/verifier.py)
- [surfaces/interactive_shell/command_registry/prerequisite_menu.py](surfaces/interactive_shell/command_registry/prerequisite_menu.py)
- [tests/core/agent_harness/test_skill_value_delivery.py](tests/core/agent_harness/test_skill_value_delivery.py)
- [tests/core/runtime/test_loop.py](tests/core/runtime/test_loop.py)
- [tests/interactive_shell/command_registry/test_prerequisite_menu.py](tests/interactive_shell/command_registry/test_prerequisite_menu.py)
- [tests/tools/test_buzz_send_message_tool.py](tests/tools/test_buzz_send_message_tool.py)
- [tests/tools/test_rocketchat_send_message_tool.py](tests/tools/test_rocketchat_send_message_tool.py)
- [tests/tools/test_slack_reply_message_tool.py](tests/tools/test_slack_reply_message_tool.py)
- [tests/tools/test_slack_send_message_tool.py](tests/tools/test_slack_send_message_tool.py)
- [tests/tools/test_telegram_send_message_tool.py](tests/tools/test_telegram_send_message_tool.py)

</details>



The Messaging Transport layer provides bi-directional communication between the OpenSRE gateway and chat platforms such as Slack, Telegram, Discord, and Buzz. It manages inbound event ingestion (messages, mentions, button clicks), authentication and security filtering, session resolution, thread history seeding, and outbound delivery formatting subject to strict platform character limits and rate guidelines.

---

## Telegram Transport & Security

The Telegram transport runs via a long-polling mechanism managed in a background thread. It handles polling updates, background task scheduling, security authorization, and session lifecycle management.

### Background Polling & Inbound Flow
The entry point `start_telegram_gateway_background` initializes the Telegram polling runtime and runs `_poll_telegram_until_stopped` in a daemon thread [gateway/transports/telegram/background.py:30-63](). The loop fetches update batches using `TelegramPoller` [gateway/transports/telegram/background.py:79-90]().

*   **Callback Queries**: Interactive inline-keyboard button clicks are dispatched to `handle_callback_query` to resolve human-in-the-loop approvals [gateway/transports/telegram/background.py:93-102]().
*   **Inbound Security & Session Rotation**: Inbound messages undergo verification via `load_telegram_credentials()` and `choose_authorized_users()` [gateway/transports/telegram/settings.py:87-104](), [gateway/transports/telegram/settings.py:165-172](). A connected private chat or allowed user list gates execution, while session rotation handles explicit resets or new chat bindings [gateway/transports/telegram/inbound_handler.py:82-90]().
*   **Concurrency & Stop Handling**: An `asyncio.Semaphore` (`max_concurrent_turns`) bounds concurrent active turns [gateway/transports/telegram/background.py:80](). The `/stop` command bypasses normal locks via `ActiveTurnRegistry` to instantly cancel running tasks [gateway/transports/telegram/background.py:107-110]().

### Telegram Client Operations
The `TelegramBotClient` class wraps outbound REST interactions against the Telegram Bot API (`sendMessage`, `editMessageText`, `answerCallbackQuery`, `sendChatAction`) using helper utilities for token redaction and JSON posting [gateway/transports/telegram/poller/client.py:20-101]().

Title: Telegram Natural Language to Code Architecture
```mermaid
graph TD
    TelegramAPI["Telegram API Endpoint"] -->|getUpdates| TelegramPoller["TelegramPoller (poller/poller.py)"]
    TelegramPoller -->|Batch Updates| Background["start_telegram_gateway_background (background.py)"]
    Background -->|Inbound Message| InboundHandler["handle_polled_inbound_telegram_message (inbound_handler.py)"]
    InboundHandler -->|Security & Scope| Settings["GatewaySettings & load_telegram_credentials (settings.py)"]
    InboundHandler -->|Turn Execution| TurnCallback["TurnCallback (turn_callback.py)"]
    TurnCallback -->|Response Chunks| BotClient["TelegramBotClient (poller/client.py)"]
    BotClient -->|sendMessage / editMessageText| TelegramAPI
```
Sources: [gateway/transports/telegram/background.py:30-135](), [gateway/transports/telegram/settings.py:22-104](), [gateway/transports/telegram/poller/client.py:20-101]()

---

## Slack Transport & Dispatch

OpenSRE supports Slack via **Socket Mode** (using WebSockets for firewalled setups) and **Events API** (HTTP webhooks). 

### Socket Mode Worker & Dispatcher
The `SlackTurnDispatcher` coordinates inbound messages through a multi-layered admission gate (`_admit`), storage scoping (`resolve_slack_scope`), and thread history seeding [gateway/transports/slack/processing/dispatcher.py:56-120]().

*   **Attention Gate**: Mentions and DMs engage immediately and reset the attention window [gateway/transports/slack/processing/dispatcher.py:121-124](). Un-tagged thread replies require prior bot participation, an open attention window, and deterministic address checks (or 1:1 DM context) [gateway/transports/slack/processing/dispatcher.py:125-145](). Rate-limited replies react with an `eyes` emoji rather than running a new turn [gateway/transports/slack/processing/dispatcher.py:146-155]().
*   **Thread Seeding**: When engaging a thread for the first time, `seed_session_from_slack_thread` reconstructs past conversation context into the session history [gateway/transports/slack/processing/thread_history.py:1-50]().
*   **Turn Output**: `SlackTurnOutput` handles real-time status updates via Slack's thread status API (`assistant.threads.setStatus`) and posts the final Markdown-formatted response with provenance and feedback blocks [gateway/transports/slack/delivery/turn_output.py:43-189]().

Title: Slack Natural Language to Code Architecture
```mermaid
graph TD
    SlackSocket["Slack Socket Mode Connection"] -->|Socket Envelopes| Dispatcher["SlackTurnDispatcher (processing/dispatcher.py)"]
    Dispatcher -->|Storage Scope| Scope["resolve_slack_scope (processing/principal.py)"]
    Dispatcher -->|Gate Decision| Attention["ThreadAttentionGate (middleware/attention.py)"]
    Dispatcher -->|History Check| Seeder["seed_session_from_slack_thread (processing/thread_history.py)"]
    Dispatcher -->|Run Turn| Output["SlackTurnOutput (delivery/turn_output.py)"]
    Output -->|set_thread_status / post_message| SlackClient["SlackMessagingClient (client.py)"]
    SlackClient -->|Outbound REST| SlackAPI["Slack API"]
```
Sources: [gateway/transports/slack/processing/dispatcher.py:56-164](), [gateway/transports/slack/delivery/turn_output.py:43-189](), [gateway/transports/slack/settings.py:32-53]()

---

## Discord & Buzz Transports

### Discord Transport
The Discord transport uses `DiscordTurnDispatcher`, adapting Discord-specific API constraints such as Unicode-based reaction emojis (`\N{EYES}`, `\N{WHITE HEAVY CHECK MARK}`, `\N{CROSS MARK}`) for turn state indication [gateway/transports/discord/dispatcher.py:47-78](). It supports thread history seeding via `seed_session_from_discord_thread` and uses embed messages for rich reporting.

### Buzz Transport
The Buzz integration and transport suite handles specialized webhook payloads and messaging delivery primitives via `integrations/buzz/tools/buzz_send_message_tool/tool.py` and session rotation logic in `gateway/transports/buzz/session_rotation.py`.

Sources: [gateway/transports/discord/dispatcher.py:53-112]()

---

## Outbound Delivery Formatting & Character Limits

Each messaging platform imposes strict constraints on payload lengths, formatting, and update frequency. Adapters inside `gateway/transports/` and `integrations/` handle these limits:

| Platform | Message Character Limit | Markdown / Rich Formatting | Key Delivery Mechanism |
| :--- | :--- | :--- | :--- |
| **Slack** | 40,000 chars per message block | Block Kit + `markdown_to_slack_mrkdwn` | `SlackTurnOutput` / `post_message` |
| **Telegram** | 4,096 chars per message | HTML / MarkdownV2 subsets | `TelegramBotClient` / `sendMessage` |
| **Discord** | 2,000 chars per message | Rich Embeds / Markdown | `DiscordTurnOutput` / Webhooks |
| **SMTP / Email** | Unbounded | HTML & Plaintext multipart | `send_email_report` |

Sources: [gateway/transports/slack/client.py:1-50](), [gateway/transports/telegram/poller/client.py:20-61]()

---

## Session Resolution & Approval Broker

Transports rely on shared gateway middleware components to maintain state and enforce safety:
*   **SessionResolver**: Maps platform-specific identifiers (such as Slack `thread_ts` or Telegram `chat_id`) to internal `SessionCore` instances, handling lazy creation and rotation [gateway/core/storage/session/resolver.py:1-50]().
*   **ApprovalBroker**: Manages human-in-the-loop tool execution gates. When an agent invokes a high-risk tool, the transport pauses execution, dispatches interactive approval buttons to the chat thread, and resumes upon receiving the callback response [gateway/core/middleware/approvals.py:13-20]().

Sources: [gateway/core/storage/session/resolver.py:1-50](), [gateway/core/middleware/approvals.py:13-20]()

---

# Page: Prompt Intake & Hosted Gateway Client

# Prompt Intake & Hosted Gateway Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/__init__.py](config/constants/__init__.py)
- [config/constants/exports.py](config/constants/exports.py)
- [config/constants/gateway.py](config/constants/gateway.py)
- [config/constants/hosted_gateway.py](config/constants/hosted_gateway.py)
- [gateway/core/prompt_intake/__init__.py](gateway/core/prompt_intake/__init__.py)
- [gateway/core/prompt_intake/jobs.py](gateway/core/prompt_intake/jobs.py)
- [gateway/core/prompt_intake/worker.py](gateway/core/prompt_intake/worker.py)
- [gateway/tests/prompt_intake/test_jobs.py](gateway/tests/prompt_intake/test_jobs.py)
- [gateway/tests/prompt_intake/test_worker.py](gateway/tests/prompt_intake/test_worker.py)
- [gateway/tests/runtime/test_turn_runner.py](gateway/tests/runtime/test_turn_runner.py)
- [gateway/tests/web/test_webapp_prompt.py](gateway/tests/web/test_webapp_prompt.py)
- [gateway/web/prompt_routes.py](gateway/web/prompt_routes.py)
- [infrastructure/process/turn_capacity/__init__.py](infrastructure/process/turn_capacity/__init__.py)
- [infrastructure/process/turn_capacity/slots.py](infrastructure/process/turn_capacity/slots.py)
- [infrastructure/turn_host/turn_runner.py](infrastructure/turn_host/turn_runner.py)
- [infrastructure/turn_host/unattended_session.py](infrastructure/turn_host/unattended_session.py)
- [integrations/hosted_gateway/__init__.py](integrations/hosted_gateway/__init__.py)
- [integrations/hosted_gateway/client.py](integrations/hosted_gateway/client.py)
- [integrations/hosted_gateway/tools/__init__.py](integrations/hosted_gateway/tools/__init__.py)
- [integrations/hosted_gateway/tools/gateway_health.py](integrations/hosted_gateway/tools/gateway_health.py)
- [integrations/hosted_gateway/tools/gateway_lifecycle.py](integrations/hosted_gateway/tools/gateway_lifecycle.py)
- [integrations/hosted_gateway/tools/gateway_prompt.py](integrations/hosted_gateway/tools/gateway_prompt.py)
- [integrations/hosted_gateway/tools/results.py](integrations/hosted_gateway/tools/results.py)
- [tests/integrations/hosted_gateway/test_client.py](tests/integrations/hosted_gateway/test_client.py)
- [tests/integrations/hosted_gateway/test_gateway_health_tool.py](tests/integrations/hosted_gateway/test_gateway_health_tool.py)
- [tests/integrations/hosted_gateway/test_gateway_lifecycle.py](tests/integrations/hosted_gateway/test_gateway_lifecycle.py)
- [tests/integrations/hosted_gateway/test_gateway_prompt.py](tests/integrations/hosted_gateway/test_gateway_prompt.py)

</details>



## Purpose and Scope

This page covers the remote prompt pipeline and hosted gateway integration in OpenSRE. It describes how prompts are received via FastAPI endpoints (`/v1/prompt`), managed and queued through `PromptQueue` and `JsonlPromptJobStore`, executed asynchronously by `PromptWorker` in unattended session contexts, and consumed client-side via `HostedGatewayClient` and associated action tools such as `ask_hosted_gateway`.

---

## 1. Remote Prompt Pipeline & Intake Architecture

The remote prompt pipeline allows clients and external integrations to submit prompts to an organization's hosted Fargate gateway. The FastAPI web application exposes prompt routes [config/constants/gateway.py:35-36]() which handle incoming submissions, status polling, answers, and cancellations.

The core data structures and state machine are managed in `gateway/core/prompt_intake/jobs.py`, backed by an in-memory queue and an optional JSONL persistence store (`JsonlPromptJobStore`) [gateway/tests/prompt_intake/test_jobs.py:102-116](). Bounded limits prevent queue exhaustion [config/constants/gateway.py:40]().

```mermaid
title "Remote Prompt Intake Architecture"
graph TD
  Client[""Client / HostedGatewayClient""] -->|"/v1/prompt"| FastAPI[""gateway/web/prompt_routes.py""]
  FastAPI --> Queue[""gateway/core/prompt_intake/jobs.py: PromptQueue""]
  Queue --> Store[""gateway/core/prompt_intake/jobs.py: JsonlPromptJobStore""]
  Queue --> Worker[""gateway/core/prompt_intake/worker.py: PromptWorker""]
```

Sources: [config/constants/gateway.py:35-86](), [gateway/core/prompt_intake/jobs.py:1-50](), [gateway/web/prompt_routes.py:1-30]()

---

## 2. Worker Execution & Unattended Sessions

Prompts taken from the `PromptQueue` are processed by `PromptWorker` [gateway/core/prompt_intake/worker.py:99-116](). Each worker thread executes turns using a `PromptTurnRunner` [gateway/core/prompt_intake/worker.py:78-93]() while enforcing concurrency separation per conversation. 

Unattended sessions handle deferred questions, approvals, and tool execution without blocking an interactive TTY, leveraging `UnattendedSessions` [gateway/tests/prompt_intake/test_worker.py:73-77]().

```mermaid
title "Worker Turn Execution and Unattended State Mapping"
graph TD
  Worker[""gateway/core/prompt_intake/worker.py: PromptWorker""] -->|Takes Job| Queue[""gateway/core/prompt_intake/jobs.py: PromptQueue""]
  Worker --> Runner[""gateway/core/prompt_intake/worker.py: PromptTurnRunner""]
  Runner --> Unattended[""infrastructure/turn_host/unattended_session.py: UnattendedSessions""]
  Unattended --> Session[""core/agent_harness/session.py: SessionCore""]
```

Sources: [gateway/core/prompt_intake/worker.py:78-164](), [gateway/tests/prompt_intake/test_worker.py:73-106]()

---

## 3. Client-Side Hosted Gateway SDK & Tools

The client-side `HostedGatewayClient` [integrations/hosted_gateway/client.py:1-40]() interacts with the OpenSRE app authenticated via account tokens [config/account.py](). It provides methods such as `send_prompt()`, `prompt_result()`, `cancel_prompt()`, and `health()`.

Action tools like `ask_hosted_gateway` [integrations/hosted_gateway/tools/gateway_prompt.py:39-51]() invoke these client methods from agent turns, parsing response states and routing user choices back through the prompt pipeline.

```mermaid
title "Client SDK to Gateway Tool Integration"
graph TD
  Tool[""integrations/hosted_gateway/tools/gateway_prompt.py: ask_hosted_gateway""] --> Client[""integrations/hosted_gateway/client.py: HostedGatewayClient""]
  Client -->|HTTP / Bearer Token| App[""OpenSRE App / Gateway API""]
  App --> Health[""integrations/hosted_gateway/client.py: GatewayHealth""]
  App --> Record[""integrations/hosted_gateway/client.py: PromptRecord""]
```

Sources: [integrations/hosted_gateway/client.py:1-45](), [integrations/hosted_gateway/tools/gateway_prompt.py:35-55](), [integrations/hosted_gateway/tools/results.py:1-35]()

---

# Page: Billing, Credits & Admission Control

# Billing, Credits & Admission Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/account.py](config/account.py)
- [config/account_credits.py](config/account_credits.py)
- [config/constants/billing.py](config/constants/billing.py)
- [config/constants/coding_agent.py](config/constants/coding_agent.py)
- [config/constants/tool_params.py](config/constants/tool_params.py)
- [gateway/core/billing/credits_client.py](gateway/core/billing/credits_client.py)
- [gateway/core/billing/turn_metering.py](gateway/core/billing/turn_metering.py)
- [gateway/tests/billing/test_credits_client.py](gateway/tests/billing/test_credits_client.py)
- [gateway/tests/billing/test_credits_smoke.py](gateway/tests/billing/test_credits_smoke.py)
- [gateway/tests/billing/test_turn_metering.py](gateway/tests/billing/test_turn_metering.py)
- [gateway/tests/runtime/test_concurrency_gate.py](gateway/tests/runtime/test_concurrency_gate.py)
- [gateway/tests/test_turn_admission_on_hosted_llm.py](gateway/tests/test_turn_admission_on_hosted_llm.py)
- [gateway/tests/web/test_webapp_alerts.py](gateway/tests/web/test_webapp_alerts.py)
- [infrastructure/alert_intake.py](infrastructure/alert_intake.py)
- [infrastructure/turn_host/concurrency.py](infrastructure/turn_host/concurrency.py)
- [integrations/coding_agent/codex_backend.py](integrations/coding_agent/codex_backend.py)
- [integrations/coding_agent/codex_home.py](integrations/coding_agent/codex_home.py)
- [tests/config/test_account_gateway_llm_route.py](tests/config/test_account_gateway_llm_route.py)
- [tests/config/test_constants.py](tests/config/test_constants.py)
- [tests/infrastructure/test_alert_intake.py](tests/infrastructure/test_alert_intake.py)
- [tests/integrations/test_coding_agent.py](tests/integrations/test_coding_agent.py)
- [tests/shared/test_account_credits.py](tests/shared/test_account_credits.py)

</details>



The billing, credits, and admission control subsystem manages resource consumption, tenant metering, concurrent turn capacity, and inbound telemetry ingestion for OpenSRE hosted and self-hosted environments. This subsystem resides primarily within `gateway/core/billing/` and `infrastructure/turn_host/`, coordinating with webapp ledgers and size-profile constraints.

---

## 1. Credit Metering & Client Architecture

The credit metering client (`gateway/core/billing/credits_client.py`) communicates with the OpenSRE webapp ledger to consume whole credits before metered agent operations [gateway/core/billing/credits_client.py:1-15]().

### Request Contract & Authentication

Consumption requests target the `/api/credits/consume` endpoint using an org-scoped gateway bearer token (`agent_bearer_token()`) and an optional idempotency header [gateway/core/billing/credits_client.py:38-126]().

```
POST /api/credits/consume
Authorization: Bearer <OPENSRE_ACCOUNT_TOKEN>
Idempotency-Key: <organization_id>:<idempotency_key>
Content-Type: application/json

{
  "amount": 1,
  "organizationId": "org_abc123",
  "reason": "slack_turn",
  "metadata": {}
}
```

### Outcomes Classification

The client maps ledger responses to the `CreditsOutcome` string enumeration [gateway/core/billing/credits_client.py:41-49]():
- `ALLOWED`: HTTP 2xx success response [gateway/core/billing/credits_client.py:159-160]().
- `DENIED`: HTTP 402 Payment Required shortfall [gateway/core/billing/credits_client.py:150-158]().
- `DISABLED`: No `OPENSRE_WEBAPP_URL` configured (self-hosted posture) [gateway/core/billing/credits_client.py:102-104]().
- `UNCONFIGURED`: Missing authentication tokens or organization ID [gateway/core/billing/credits_client.py:110-112]().
- `UNAVAILABLE`: Network transport errors or server-side HTTP failures [gateway/core/billing/credits_client.py:134-140](), [gateway/core/billing/credits_client.py:161-162]().

### Diagram: Natural Language Space to Code Entity Space

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""TenantChatTurn"""] --> B[""CheckCreditBalance"""]
        B --> C[""RefuseUserOnShortfall"""]
    end

    subgraph "CodeEntitySpace"
        D[""consume_credits()"""] --> E[""CreditsOutcome.DENIED"""]
        F[""_classify_response()"""] --> G[""HTTPStatus.PAYMENT_REQUIRED"""]
        H[""CreditsOutcome.ALLOWED"""] --> I[""response.is_success""]
    end

    A -.-> D
    B -.-> F
    C -.-> E
```

Sources: `gateway/core/billing/credits_client.py:41-163`, `config/constants/billing.py:1-42`

---

## 2. Turn Metering & Hosted LLM Admission

The turn metering module (`gateway/core/billing/turn_metering.py`) binds credit requirements to active execution contexts using Python `contextvars` and decides whether agent execution may proceed [gateway/core/billing/turn_metering.py:1-84]().

### Context Binding and Admission Logic

- `bound_turn_metering()` sets a `TurnMeteringRequest` context variable containing the organization ID, execution reason, and transport-specific idempotency key [gateway/core/billing/turn_metering.py:32-58]().
- `admit_metered_turn()` checks if an explicit hosted LLM route (`account_llm_route()`) is active. If so, per-token metering handles billing downstream, bypassing flat turn charges [gateway/core/billing/turn_metering.py:60-70]().
- If self-hosted or standard telemetry applies, `consume_credits()` is invoked. If denied, `on_denied()` triggers surface-specific rejections [gateway/core/billing/turn_metering.py:71-80]().

```mermaid
sequenceDiagram
    participant Transport as "TransportLayer"
    participant Metering as "bound_turn_metering"
    participant Admit as "admit_metered_turn"
    participant Client as "consume_credits"
    participant Webapp as "WebappLedger"

    Transport->>Metering: "Enter context with idempotency_key"
    Transport->>Admit: "admit_metered_turn()"
    Admit->>Client: "consume_credits(org, reason, key)"
    Client->>Webapp: "POST /api/credits/consume"
    Webapp-->>Client: "HTTP 200 OK / 402 Payment Required"
    Client-->>Admit: "CreditsOutcome"
    Admit-->>Transport: "Proceed or Raise/Deny"
```

Sources: `gateway/core/billing/turn_metering.py:32-84`, `gateway/core/billing/credits_client.py:70-143`

---

## 3. Concurrency Gates & Size Profiles

Concurrency control protects gateway runtimes from overload by limiting parallel turn execution (`infrastructure/turn_host/concurrency.py`) [gateway/tests/runtime/test_concurrency_gate.py:1-31]().

### Turn Concurrency Gate

`TurnConcurrencyGate` maintains an internal semaphore bound to deployment size profiles (`SizeProfile`) or explicit environment overrides (`OPENSRE_MAX_CONCURRENT_TURNS`) [gateway/tests/runtime/test_concurrency_gate.py:20-25](), [gateway/tests/runtime/test_concurrency_gate.py:173-176]().

| Size Profile | Default Concurrent Turns |
| :--- | :--- |
| `SizeProfile.SMALL` | `1` [gateway/tests/runtime/test_concurrency_gate.py:21]() |
| `SizeProfile.MEDIUM` | `2` [gateway/tests/runtime/test_concurrency_gate.py:22]() |
| `SizeProfile.LARGE` | `4` [gateway/tests/runtime/test_concurrency_gate.py:23]() |

When concurrency limits are saturated, callers receive a standardized rejection response: `"OpenSRE is at capacity. Please try again shortly."` [gateway/tests/runtime/test_concurrency_gate.py:74]()

Sources: `infrastructure/turn_host/concurrency.py:1-190`, `gateway/tests/runtime/test_concurrency_gate.py:1-190`

---

## 4. Account Credits & Local Authentication

Account credit queries (`config/account_credits.py`) parse and cache balance reports for personal CLI logins or self-hosted gateway instances [config/account_credits.py:1-122]().

### Caching Strategy & Payloads

- `AccountCredits` stores total balances, monthly allocations, limits, top-ups, reset timestamps, and plan IDs [config/account_credits.py:58-68]().
- Cached reads use a short TTL (`_CACHE_TTL_SEC = 5.0`) which extends for funded balances (`_FUNDED_CACHE_TTL_SEC = 60.0`) to minimize round-trips while preserving fail-closed 402 guarantees [config/account_credits.py:31-34]().

Sources: `config/account_credits.py:1-122`, `config/account.py:1-204`

---

## 5. Webapp Alerts Intake & Inbox

The gateway web application (`gateway/web/webapp.py`) provides an inbound alert intake route (`POST /alerts`) that queues alerts for asynchronous processing [gateway/tests/web/test_webapp_alerts.py:1-49]().

### Security and Rate Limiting

- **Loopback & Token Validation**: Requests originating from non-loopback IPs require a valid Bearer token (`OPENSRE_ALERT_LISTENER_TOKEN`), failing with `401 Unauthorized` or `403 Forbidden` otherwise [gateway/tests/web/test_webapp_alerts.py:94-118]().
- **Payload Constraints**: Oversized bodies trigger `413 Request Entity Too Large` based on `MAX_REQUEST_BODY_BYTES` [gateway/tests/web/test_webapp_alerts.py:87-91]().
- **Inbox Queueing**: Valid alerts enter an `AlertInbox` queue. When capacity is exceeded, the oldest alert is dropped and a warning is returned [gateway/tests/web/test_webapp_alerts.py:50-57]().

Sources: `gateway/tests/web/test_webapp_alerts.py:1-119`, `config/constants/http.py:1-20`

---

# Page: Infrastructure & Platform Services

# Infrastructure & Platform Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bootstrap/frozen_ca_bundle.py](bootstrap/frozen_ca_bundle.py)
- [bootstrap/process.py](bootstrap/process.py)
- [config/constants/analytics.py](config/constants/analytics.py)
- [config/constants/tls.py](config/constants/tls.py)
- [infrastructure/analytics/METRICS.md](infrastructure/analytics/METRICS.md)
- [infrastructure/analytics/README.md](infrastructure/analytics/README.md)
- [infrastructure/analytics/capture.py](infrastructure/analytics/capture.py)
- [infrastructure/analytics/events.py](infrastructure/analytics/events.py)
- [infrastructure/analytics/prompt_log/recorder.py](infrastructure/analytics/prompt_log/recorder.py)
- [infrastructure/analytics/provider.py](infrastructure/analytics/provider.py)
- [infrastructure/analytics/react_turn.py](infrastructure/analytics/react_turn.py)
- [infrastructure/deployment/packaging/release_manifest.py](infrastructure/deployment/packaging/release_manifest.py)
- [opensre.spec](opensre.spec)
- [surfaces/cli/__main__.py](surfaces/cli/__main__.py)
- [surfaces/cli/app.py](surfaces/cli/app.py)
- [surfaces/cli/commands/package_smoke.py](surfaces/cli/commands/package_smoke.py)
- [surfaces/cli/telemetry.py](surfaces/cli/telemetry.py)
- [tests/analytics/_integrity_process.py](tests/analytics/_integrity_process.py)
- [tests/analytics/test_capture.py](tests/analytics/test_capture.py)
- [tests/analytics/test_integrity_environments.py](tests/analytics/test_integrity_environments.py)
- [tests/analytics/test_provider.py](tests/analytics/test_provider.py)
- [tests/analytics/test_react_turn.py](tests/analytics/test_react_turn.py)
- [tests/bootstrap/test_frozen_ca_bundle.py](tests/bootstrap/test_frozen_ca_bundle.py)
- [tests/bootstrap/test_process.py](tests/bootstrap/test_process.py)
- [tests/cli/test_exception_reporting.py](tests/cli/test_exception_reporting.py)
- [tests/cli/test_main.py](tests/cli/test_main.py)
- [tests/cli/test_package_smoke.py](tests/cli/test_package_smoke.py)
- [tests/cli/test_version_cmd.py](tests/cli/test_version_cmd.py)
- [tests/packaging/test_frozen_entrypoint.py](tests/packaging/test_frozen_entrypoint.py)
- [tests/packaging/test_release_manifest.py](tests/packaging/test_release_manifest.py)

</details>



The `infrastructure/` subsystem provides core platform services across OpenSRE, including anonymous usage analytics, operational observability, safety guardrails, file storage synchronization, and release packaging. This page serves as a high-level overview of these foundational components. For granular technical details, refer to the child pages:
- [Analytics & Usage Tracking](#9.1)
- [Observability, Safety & Sandbox](#9.2)
- [File Storage & Remote Sync](#9.3)
- [Packaging & Deployment](#9.4)

---

## 9.1 Analytics & Usage Tracking

OpenSRE tracks high-level product usage through an asynchronous, non-blocking queue (`queue.Queue`) backed by a background worker thread (`infrastructure/analytics/provider.py`) [infrastructure/analytics/provider.py:25-48](). Events conform to a strict schema version and are signed via HMAC-SHA256 headers before posting to the analytics ingestion API (`infrastructure/analytics/README.md`) [infrastructure/analytics/README.md:1-37]().

*   **Anonymous Identity**: Installs generate a persistent `anonymous_id` stored locally at `~/.opensre/anonymous_id` using atomic file locking [infrastructure/analytics/provider.py:39-62]().
*   **Event Vocabulary**: Structured lifecycle events are defined via the `Event` `StrEnum` (`infrastructure/analytics/events.py`), covering command invocations, onboarding milestones, and agent actions [infrastructure/analytics/events.py:7-81]().
*   **Opt-Out Controls**: Users can explicitly opt out of telemetry by setting environment variables such as `OPENSRE_NO_TELEMETRY=1`, `OPENSRE_ANALYTICS_DISABLED=1`, or `DO_NOT_TRACK=1` [infrastructure/analytics/provider.py:171-178]().

For details, see [Analytics & Usage Tracking](#9.1).

Sources: [infrastructure/analytics/provider.py:25-178](), [infrastructure/analytics/events.py:7-81](), [infrastructure/analytics/README.md:1-37]()

---

## 9.2 Observability, Safety & Sandbox

The observability and safety layers combine error reporting, tracing, PII masking, and network-isolated code execution.
*   **Observability**: Integrates Sentry for structured error reporting (`infrastructure/observability/errors/sentry.py`) [test/cli/test_main.py:128-130]() while stripping sensitive context from exception payloads.
*   **Safety Sandbox**: The Python execution runner (`infrastructure/safety/sandbox/runner.py`) isolates generated code by blocking network sockets, restricting filesystem writes, and overriding dangerous subprocess primitives [infrastructure/safety/sandbox/runner.py:1-101]().
*   **Guardrails & Masking**: Enforces kill switches and PII masking before data exits the local process boundary.

For details, see [Observability, Safety & Sandbox](#9.2).

Sources: [infrastructure/analytics/provider.py:128-130](), [infrastructure/safety/sandbox/runner.py:1-101]()

---

## 9.3 File Storage & Remote Sync

The file storage subsystem (`infrastructure/filestorage`) abstracts storage providers (S3, Vercel Blob, and local disk) behind a unified registry service. It enforces bucket exposure rules and exclusion filters, powering the remote-sync push/pull workflow used to share session artifacts across environments.

For details, see [File Storage & Remote Sync](#9.3).

---

## 9.4 Packaging & Deployment

OpenSRE supports packaging via PyInstaller (`opensre.spec`) and containerization via Dockerfiles (`infrastructure/deployment`) [opensre.spec:1-75]().
*   **Release Manifest**: Defines deterministic code and data inputs, hidden imports, and skill file bundling requirements (`infrastructure/deployment/packaging/release_manifest.py`) [tests/packaging/test_release_manifest.py:9-13]().
*   **Distribution**: Manages version synchronization (`sync_release_version`), EC2 deployment assets, and Cloudflare installation proxies.

For details, see [Packaging & Deployment](#9.4).

Sources: [opensre.spec:1-75](), [tests/packaging/test_release_manifest.py:9-13]()

---

### Relationship Diagrams

**Analytics and Observability Architecture**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        CLI["User CLI Command"]
        AgentTurn["Agent ReAct Turn"]
    end

    subgraph "Code_Entity_Space"
        App["surfaces.cli.app"]
        Provider["infrastructure.analytics.provider.get_analytics()"]
        Events["infrastructure.analytics.events.Event"]
        Sentry["infrastructure.observability.errors.sentry"]
    end

    subgraph "External_Sinks"
        PostHog["PostHog Ingest API"]
        SentryAPI["Sentry Error Reporting"]
    end

    CLI --> App
    AgentTurn --> App
    App --> Provider
    Provider --> Events
    Provider --> PostHog
    App --> Sentry
    Sentry --> SentryAPI
```
Sources: [infrastructure/analytics/provider.py:25-48](), [infrastructure/analytics/events.py:7-81](), [surfaces/cli/app.py:36-49]()

**Safety Sandbox & Packaging Architecture**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        PythonTool["Python Code Execution Tool"]
        BuildCmd["PyInstaller Release Build"]
    end

    subgraph "Code_Entity_Space"
        Runner["infrastructure.safety.sandbox.runner.run_python_sandbox"]
        Spec["opensre.spec"]
        Manifest["infrastructure.deployment.packaging.release_manifest"]
    end

    subgraph "Enforced_Boundaries"
        SocketBlock["_BlockedSocket Network Guard"]
        FileBlock["_restricted_open FS Guard"]
        Bundle["PyInstaller Onedir/Onefile Bundle"]
    end

    PythonTool --> Runner
    Runner --> SocketBlock
    Runner --> FileBlock
    BuildCmd --> Spec
    Spec --> Manifest
    Manifest --> Bundle
```
Sources: [infrastructure/safety/sandbox/runner.py:42-101](), [opensre.spec:1-75](), [tests/packaging/test_release_manifest.py:9-13]()

***

### Child Pages
- [Analytics & Usage Tracking](#9.1)
- [Observability, Safety & Sandbox](#9.2)
- [File Storage & Remote Sync](#9.3)
- [Packaging & Deployment](#9.4)

---

# Page: Analytics & Usage Tracking

# Analytics & Usage Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/analytics.py](config/constants/analytics.py)
- [config/constants/secrets.py](config/constants/secrets.py)
- [config/secrets/backend.py](config/secrets/backend.py)
- [config/secrets/local_file.py](config/secrets/local_file.py)
- [config/secrets/store.py](config/secrets/store.py)
- [infrastructure/analytics/METRICS.md](infrastructure/analytics/METRICS.md)
- [infrastructure/analytics/README.md](infrastructure/analytics/README.md)
- [infrastructure/analytics/capture.py](infrastructure/analytics/capture.py)
- [infrastructure/analytics/events.py](infrastructure/analytics/events.py)
- [infrastructure/analytics/prompt_log/recorder.py](infrastructure/analytics/prompt_log/recorder.py)
- [infrastructure/analytics/provider.py](infrastructure/analytics/provider.py)
- [infrastructure/analytics/react_turn.py](infrastructure/analytics/react_turn.py)
- [infrastructure/analytics/usage_context.py](infrastructure/analytics/usage_context.py)
- [surfaces/cli/__main__.py](surfaces/cli/__main__.py)
- [surfaces/cli/app.py](surfaces/cli/app.py)
- [surfaces/cli/commands/integrations.py](surfaces/cli/commands/integrations.py)
- [surfaces/cli/telemetry.py](surfaces/cli/telemetry.py)
- [surfaces/interactive_shell/runtime/background/workers.py](surfaces/interactive_shell/runtime/background/workers.py)
- [surfaces/interactive_shell/runtime/core/turn_accounting.py](surfaces/interactive_shell/runtime/core/turn_accounting.py)
- [surfaces/interactive_shell/runtime/startup/deferred_work.py](surfaces/interactive_shell/runtime/startup/deferred_work.py)
- [surfaces/interactive_shell/runtime/startup/initial_input.py](surfaces/interactive_shell/runtime/startup/initial_input.py)
- [surfaces/interactive_shell/runtime/startup/tool_registry_prewarm.py](surfaces/interactive_shell/runtime/startup/tool_registry_prewarm.py)
- [surfaces/interactive_shell/runtime/subprocess_runner/background_task_executor.py](surfaces/interactive_shell/runtime/subprocess_runner/background_task_executor.py)
- [surfaces/interactive_shell/runtime/turn_host.py](surfaces/interactive_shell/runtime/turn_host.py)
- [surfaces/shared/integration_telemetry.py](surfaces/shared/integration_telemetry.py)
- [tests/analytics/_integrity_process.py](tests/analytics/_integrity_process.py)
- [tests/analytics/test_capture.py](tests/analytics/test_capture.py)
- [tests/analytics/test_cli_session_identity.py](tests/analytics/test_cli_session_identity.py)
- [tests/analytics/test_integrity_environments.py](tests/analytics/test_integrity_environments.py)
- [tests/analytics/test_property_evidence.py](tests/analytics/test_property_evidence.py)
- [tests/analytics/test_provider.py](tests/analytics/test_provider.py)
- [tests/analytics/test_react_turn.py](tests/analytics/test_react_turn.py)
- [tests/analytics/test_usage_context.py](tests/analytics/test_usage_context.py)
- [tests/cli/test_exception_reporting.py](tests/cli/test_exception_reporting.py)
- [tests/cli/test_main.py](tests/cli/test_main.py)
- [tests/cli/test_version_cmd.py](tests/cli/test_version_cmd.py)
- [tests/config/test_auth_enums.py](tests/config/test_auth_enums.py)
- [tests/config/test_secret_store.py](tests/config/test_secret_store.py)
- [tests/interactive_shell/runtime/test_deferred_startup_work.py](tests/interactive_shell/runtime/test_deferred_startup_work.py)
- [tests/interactive_shell/runtime/test_spinner_ticker.py](tests/interactive_shell/runtime/test_spinner_ticker.py)
- [tests/interactive_shell/telemetry/test_integration_snapshot.py](tests/interactive_shell/telemetry/test_integration_snapshot.py)

</details>



OpenSRE incorporates an anonymous telemetry and usage tracking system powered by PostHog to track CLI usage, onboarding success rates, investigation performance, and prompt/response flows. The system is designed with a privacy-first approach, utilizing anonymous identifiers, background worker thread queueing, HMAC-signed envelopes, and clear opt-out mechanisms.

## Purpose & Scope

The `infrastructure/analytics/` package implements the analytics provider, background worker queue, HMAC-signed request envelopes, event vocabulary, capture API, anonymous identity management, installation marker states, usage context enrichment, prompt log recording, and ReAct turn telemetry. This page details the internal architecture, delivery mechanisms, and data contracts.

Sources: [infrastructure/analytics/README.md:1-24](), [infrastructure/analytics/provider.py:1-36]()

## Analytics Provider, Queue & HMAC-Signed Envelopes

The telemetry system operates as a singleton provider managing a background worker thread (`_worker_loop`) to ensure that telemetry collection never blocks the main execution flow of the CLI or agent [infrastructure/analytics/README.md:5-10](), [infrastructure/analytics/provider.py:284-386]().

### Data Flow & Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        "User CLI Command" --> "Trigger Telemetry"
    end

    subgraph "Code Entity Space"
        "Trigger Telemetry" --> capture_cli_invoked["capture_cli_invoked()"]
        capture_cli_invoked --> Analytics_capture["Analytics.capture()"]
        Analytics_capture -- "Enqueue _Envelope" --> Queue["queue.Queue (_QUEUE_SIZE = 128)"]
        
        subgraph "Background Worker Thread"
            Queue -- "Dequeue" --> worker_loop["Analytics._worker_loop()"]
            worker_loop --> sign_envelope["HMAC-SHA256 Signatures & Envelopes"]
            sign_envelope --> send_request["Analytics._send() via httpx.Client"]
            send_request -- "POST /api/analytics/events" --> PostHogAPI["PostHog / Hosted Webapp"]
        end
    end

    style PostHogAPI stroke-dasharray: 5 5
```
**Sources:** [infrastructure/analytics/README.md:5-37](), [infrastructure/analytics/provider.py:284-386](), [infrastructure/analytics/capture.py:93-106]()

### Key Components & Mechanisms
- **Singleton Access**: Managed via `get_analytics()` [infrastructure/analytics/provider.py:465-476]() which initializes the background queue and worker thread on demand.
- **Queue & Worker**: Events are queued in a thread-safe `queue.Queue` capped at `_QUEUE_SIZE = 128` [infrastructure/analytics/provider.py:76-76](). A daemon thread processes items with a send timeout (`_SEND_TIMEOUT = 2.0`) [infrastructure/analytics/provider.py:77-77]().
- **HMAC-Signed Envelopes**: Authenticated requests are HMAC-SHA256 signed over the timestamp (`X-OpenSRE-Timestamp`) and exact JSON payload bytes using the configured personal bearer token (`osre_pat_...`) or `AGENT_USAGE_SECRET` [infrastructure/analytics/README.md:25-36](), [config/constants/analytics.py:38-41]().
- **Graceful Shutdown**: Registered via `atexit`, `shutdown_analytics()` drains pending queue events with a bounded timeout (`_SHUTDOWN_WAIT = 0.5`) before process termination [infrastructure/analytics/provider.py:78-82]().

Sources: [infrastructure/analytics/README.md:1-37](), [infrastructure/analytics/provider.py:76-82](), [config/constants/analytics.py:38-41]()

## Event Vocabulary & Capture API

Events are formally specified as the `Event` `StrEnum` in `infrastructure/analytics/events.py` [infrastructure/analytics/events.py:21-115](). The capture API in `infrastructure/analytics/capture.py` provides high-level helper functions for recording structured product activities.

| Category | Events & Functions |
| :--- | :--- |
| **Lifecycle & Auth** | `ACCOUNT_AUTHENTICATED`, `CLI_AUTH_STARTED`, `SIGN_IN_PROMPTED`, `SIGN_IN_SELECTED`, `STAY_SIGNED_OUT_SELECTED`, `INSTALL_DETECTED` [infrastructure/analytics/events.py:23-32]() |
| **Onboarding** | `ONBOARD_STARTED`, `ONBOARD_COMPLETED`, `ONBOARD_FAILED` [infrastructure/analytics/events.py:37-39]() |
| **Integrations** | `INTEGRATION_SETUP_STARTED`, `INTEGRATION_VERIFIED`, `GITHUB_CONNECTION_SNAPSHOT` [infrastructure/analytics/events.py:42-46]() |
| **Terminal & ReAct** | `TERMINAL_ACTIONS_PLANNED`, `TERMINAL_ACTIONS_EXECUTED`, `TERMINAL_TURN_SUMMARIZED`, `REACT_TURN_COMPLETED`, `AGENT_TOOL_CALL_COMPLETED` [infrastructure/analytics/events.py:50-56]() |
| **Gateway Turns** | `GATEWAY_TURN_STARTED`, `GATEWAY_TURN_COMPLETED`, `GATEWAY_TURN_FAILED` [infrastructure/analytics/events.py:73-75]() |
| **Scheduled Tasks** | `SCHEDULED_TASK_STARTED`, `SCHEDULED_TASK_COMPLETED`, `SCHEDULED_TASK_FAILED` [infrastructure/analytics/events.py:88-91]() |

Sources: [infrastructure/analytics/capture.py:1-191](), [infrastructure/analytics/events.py:21-115]()

## Anonymous ID & Installation State

The telemetry client maintains persistent anonymous identities and tracks installation detection states to avoid duplicate counts.

- **Anonymous ID Persistence**: Stored at `~/.opensre/anonymous_id` (`_ANONYMOUS_ID_PATH`) [infrastructure/analytics/provider.py:60-60](). It uses atomic file writing (`_write_text_atomic`) to prevent corruption during crashes.
- **Install State & Markers**: The first-run marker file `installed` (`_FIRST_RUN_PATH`) [infrastructure/analytics/provider.py:61-61]() tracks whether installation detection has fired. `capture_install_detected_if_needed()` ensures `INSTALL_DETECTED` is emitted exactly once per installation lifecycle [tests/analytics/test_provider.py:86-102]().
- **Opt-Out Control**: Telemetry can be globally disabled via environment variables `OPENSRE_NO_TELEMETRY`, `OPENSRE_ANALYTICS_DISABLED`, or `DO_NOT_TRACK` [infrastructure/analytics/provider.py:171-178]().

Sources: [infrastructure/analytics/provider.py:59-62](), [infrastructure/analytics/install_state.py](), [tests/analytics/test_provider.py:86-102]()

## Usage Context & Organization Grouping

OpenSRE tracks execution contexts across different surfaces (CLI, Slack, Telegram, Discord, Buzz) using `UsageSurface` and context managers [infrastructure/analytics/usage_context.py:30-41]().

- **Context Binding**: `bound_usage_context()` stamps active events with `organization_id`, `surface`, and `session_id` [tests/analytics/test_usage_context.py:79-93]().
- **Group Analytics**: Organizations are mapped as PostHog groups (`ORGANIZATION_GROUP_TYPE`) [tests/analytics/test_usage_context.py:88-88](). The provider automatically emits `$groupidentify` payloads to synchronize organization attributes [tests/analytics/test_usage_context.py:131-157]().

Sources: [infrastructure/analytics/usage_context.py](), [tests/analytics/test_usage_context.py:79-157]()

## Prompt Log Recorder & ReAct Turn Telemetry

The prompt logging subsystem (`infrastructure/analytics/prompt_log/recorder.py`) and ReAct turn telemetry capture agent turns, model parameters, execution latency, and token metrics.

```mermaid
classDiagram
    class PromptRecorder {
        +current() PromptRecorder
        +set_properties(properties)
        +set_model_prompt(system, skill, context)
        +set_model_blocks(blocks)
        +record_turn_outcome(outcome)
        +flush()
    }

    class PromptLogConfig {
        <<configuration>>
        +local_log_enabled: bool
        +posthog_ai_enabled: bool
    }

    class CaptureAI {
        +capture_ai_generation()
    }

    PromptRecorder --> PromptLogConfig : uses
    PromptRecorder --> CaptureAI : flushes to PostHog AI
```
**Sources:** [infrastructure/analytics/prompt_log/recorder.py:100-173](), [infrastructure/analytics/react_turn.py]()

- **PromptRecorder**: Captures `(prompt, response)` pairs per turn, tracking input tokens, output tokens, provider errors, and system/skill prompt boundaries [infrastructure/analytics/prompt_log/recorder.py:100-173]().
- **ReAct Turn Telemetry**: Records tool invocation counts, plan completion status, and fallback rates via `REACT_TURN_COMPLETED` [infrastructure/analytics/events.py:53-56]() and `capture_gateway_turn_completed()` [infrastructure/analytics/capture.py:163-190]().

Sources: [infrastructure/analytics/prompt_log/recorder.py:100-173](), [infrastructure/analytics/react_turn.py]()

## METRICS Contract & KPI Queries

OpenSRE maintains strict analytical definitions and KPI queries in `METRICS.md` and `capture.py` [infrastructure/analytics/README.md:1-3](), [infrastructure/analytics/capture.py:40-83]().

### Core KPI Query Inventory
- **terminal_action_execution_success_rate**: Measures success percentage of executed terminal actions against planned counts [infrastructure/analytics/capture.py:40-51]().
- **terminal_fallback_rate**: Tracks the ratio of terminal turns falling back to direct LLM conversational handling [infrastructure/analytics/capture.py:52-64]().

Sources: [infrastructure/analytics/README.md:1-3](), [infrastructure/analytics/capture.py:40-83](), [infrastructure/analytics/METRICS.md]()

---

# Page: Observability, Safety & Sandbox

# Observability, Safety & Sandbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [config/runtime_metadata/__init__.py](config/runtime_metadata/__init__.py)
- [config/runtime_metadata/build_info.py](config/runtime_metadata/build_info.py)
- [docs/custom.css](docs/custom.css)
- [docs/daily-updates/2026-04-28.mdx](docs/daily-updates/2026-04-28.mdx)
- [docs/daily-updates/2026-04-29.mdx](docs/daily-updates/2026-04-29.mdx)
- [docs/daily-updates/2026-04-30.mdx](docs/daily-updates/2026-04-30.mdx)
- [docs/daily-updates/2026-05-01.mdx](docs/daily-updates/2026-05-01.mdx)
- [docs/daily-updates/2026-05-02.mdx](docs/daily-updates/2026-05-02.mdx)
- [docs/daily-updates/2026-05-03.mdx](docs/daily-updates/2026-05-03.mdx)
- [docs/daily-updates/2026-05-04.mdx](docs/daily-updates/2026-05-04.mdx)
- [docs/daily-updates/2026-05-05.mdx](docs/daily-updates/2026-05-05.mdx)
- [docs/daily-updates/overview.mdx](docs/daily-updates/overview.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/index.mdx](docs/index.mdx)
- [docs/sidebar.css](docs/sidebar.css)
- [infrastructure/safety/sandbox/runner.py](infrastructure/safety/sandbox/runner.py)
- [surfaces/cli/account_auth.py](surfaces/cli/account_auth.py)
- [surfaces/cli/commands/account.py](surfaces/cli/commands/account.py)
- [surfaces/interactive_shell/command_registry/cli_parity.py](surfaces/interactive_shell/command_registry/cli_parity.py)
- [surfaces/interactive_shell/runtime/agent_presentation.py](surfaces/interactive_shell/runtime/agent_presentation.py)
- [tests/cli/test_account_command.py](tests/cli/test_account_command.py)
- [tests/config/test_runtime_metadata.py](tests/config/test_runtime_metadata.py)
- [tests/config/test_runtime_metadata_perf.py](tests/config/test_runtime_metadata_perf.py)
- [tests/fleet_monitoring/test_lifecycle.py](tests/fleet_monitoring/test_lifecycle.py)
- [tests/fleet_monitoring/test_probe.py](tests/fleet_monitoring/test_probe.py)
- [tests/fleet_monitoring/test_tail.py](tests/fleet_monitoring/test_tail.py)
- [tests/infrastructure/safety/guardrails/test_kill_switch_matrix.py](tests/infrastructure/safety/guardrails/test_kill_switch_matrix.py)
- [tests/interactive_shell/runtime/test_agent_presentation.py](tests/interactive_shell/runtime/test_agent_presentation.py)
- [tests/sandbox/test_runner.py](tests/sandbox/test_runner.py)
- [tests/tools/test_python_execution_runtime_inputs.py](tests/tools/test_python_execution_runtime_inputs.py)
- [tests/tools/test_python_execution_tool.py](tests/tools/test_python_execution_tool.py)
- [tests/tools/test_telemetry.py](tests/tools/test_telemetry.py)
- [tests/utils/polling.py](tests/utils/polling.py)
- [tests/utils/test_polling.py](tests/utils/test_polling.py)
- [tools/registry_discovery.py](tools/registry_discovery.py)
- [tools/system/fleet_monitoring/probe.py](tools/system/fleet_monitoring/probe.py)
- [tools/system/python_execution_tool/__init__.py](tools/system/python_execution_tool/__init__.py)

</details>



This section covers the internal observability, secure execution infrastructure, error reporting, and safety mechanisms of OpenSRE. It details how the agent monitors its performance via OpenTelemetry and Sentry, executes untrusted diagnostic code in a secure sandbox (`infrastructure/safety/sandbox`), manages sensitive data through masking and guardrails, and structures runtime metadata.

---

## 1. Python Sandbox Runner & Security Model

The Sandbox Runner provides a secure environment for executing arbitrary Python code generated by the LLM during an investigation. This is primarily used by the `PythonExecutionTool` (`execute_python_code`) to perform calculations, transform evidence, or analyze log patterns without risking the host system [tools/system/python_execution_tool/__init__.py:30-46]().

### 1.1 Implementation & Security Preambles
The sandbox is implemented in `infrastructure/safety/sandbox/runner.py` and operates by spawning a separate subprocess using `subprocess.run` [infrastructure/safety/sandbox/runner.py:100-112](). Security is enforced through a strict "Preamble" injection strategy.

Before user-provided code executes, a `_SANDBOX_PREAMBLE` is prepended to the script [infrastructure/safety/sandbox/runner.py:122-125](). This preamble enforces:
*   **Network Block**: Replaces `socket.socket`, `socket.create_connection`, and `socket.getaddrinfo` with functions/classes that raise `PermissionError` [infrastructure/safety/sandbox/runner.py:27-40]() unless `allow_network=True` is explicitly passed [tools/system/python_execution_tool/__init__.py:95-101]().
*   **Filesystem Restriction**: Wraps built-in `open()`. It permits reading but restricts write, append, and exclusive-create operations (`w`, `a`, `x`) exclusively to `OPENSRE_TMP_DIR` [infrastructure/safety/sandbox/runner.py:44-60]().
*   **Subprocess Block**: Disables `subprocess` and `os` module process-spawning capabilities (`Popen`, `run`, `system`, `popen`) by replacing them with stubs raising `PermissionError` [infrastructure/safety/sandbox/runner.py:62-76]().

### 1.2 Data Flow: Diagnostic Code Execution & Natural Language Bridge

The following diagram bridges natural language concepts of script execution to the underlying code entities in `tools/system/python_execution_tool/__init__.py` and `infrastructure/safety/sandbox/runner.py`.

**Sandbox Execution Flow to Code Entities**
```mermaid
sequenceDiagram
    participant NL as "Natural Language: Execute Python Tool"
    participant T as "PythonExecutionTool [tools/system/python_execution_tool/__init__.py]"
    participant R as "run_python_sandbox [infrastructure/safety/sandbox/runner.py]"
    participant F as "Temporary Script (.py)"
    participant P as "Python Subprocess"

    NL->>T: "User approves tool call with python code"
    T->>R: "run(code, inputs, timeout, allow_network)"
    R->>R: "Inject _SANDBOX_PREAMBLE & serialize inputs"
    R->>F: "Write full code to NamedTemporaryFile"
    R->>P: "subprocess.run([sys.executable, tmp_path])"
    Note over P: Preamble runs first:<br/>blocks network, restricts open(), disables subprocess
    P-->>R: "Return stdout, stderr, exit_code"
    R->>R: "Cleanup Temporary File"
    R-->>T: "Return SandboxResult dict"
```
**Sources:** [tools/system/python_execution_tool/__init__.py:128-145](), [infrastructure/safety/sandbox/runner.py:98-184]()

### 1.3 Sandbox Configuration & Limits
The sandbox enforces strict resource constraints:
*   **Default Timeout**: 30 seconds [infrastructure/safety/sandbox/runner.py:17]().
*   **Maximum Timeout**: 60 seconds [infrastructure/safety/sandbox/runner.py:18]().
*   **Input Injection**: Data passed to the `inputs` argument is serialized to JSON and injected as a global `inputs` variable within the sandbox scope, augmented with `opensre_runtime` facts [tools/system/python_execution_tool/__init__.py:80-89]().
*   **Interpreter Discovery**: Scans for a valid Python 3 interpreter on the host `PATH`, skipping broken candidates [infrastructure/safety/sandbox/runner.py:228-250]().

**Sources:** [infrastructure/safety/sandbox/runner.py:17-250](), [tools/system/python_execution_tool/__init__.py:73-122]()

---

## 2. Error Monitoring, Telemetry & Sentry Integration

OpenSRE integrates Sentry for runtime error monitoring, applying structured tags and aggressive PII scrubbing so investigation data never leaks.

### 2.1 Tool-Level Telemetry & Error Reporting
Every tool in the registry wraps its execution to capture errors. If an underlying client (e.g., `boto3`, `httpx`) raises an exception, error handlers report it with contextual tags such as `tool_name` and `source` [tests/tools/test_telemetry.py:1-17]().

### 2.2 Scrubbing Logic & Severity Mapping
*   **Severity Splits**: Cloud client errors (e.g., `botocore.exceptions.ClientError` in EKS or AWS tools) are logged at `WARNING` severity rather than `ERROR` to distinguish environment access restrictions from code bugs [tests/tools/test_telemetry.py:10-13]().
*   **Captured Events**: `CapturedSentryEvent` captures scopes, flattening tags into `extra` with a `tag.` prefix to preserve context [tests/tools/test_telemetry.py:32-40]().

**Sources:** [tests/tools/test_telemetry.py:1-100]()

---

## 3. Guardrails, Kill Switch & Masking Subsystem

The platform architecture enforces runtime safety via guardrail engines, kill switches, and reversible PII masking.

### 3.1 Guardrails Engine & Kill Switch
The guardrails engine evaluates pre-execution rules (`GuardrailRule`) to verify whether an action is permitted.
*   **Guardrail Decisions**: Return outcomes of type `ALLOW`, `BLOCK`, or `NOTIFY`.
*   **Kill Switch**: A global safety switch capable of halting all autonomous tool execution or outbound network requests immediately upon administrative trigger.
*   **Audit Logger**: Records every attempted tool invocation, parameterized inputs (post-masking), and the resulting guardrail decision.

### 3.2 Masking Context & Policy
The `MaskingContext` tracks state placeholders for ongoing investigations, maintaining a stable `placeholder_map` across session transcripts.
*   **Detectors**: Specialized regex and entity-matching detectors locate PII, API tokens, database URIs, and internal IP addresses.
*   **MaskingPolicy**: Dictates redaction rules based on surface sensitivity and credential blocklists (e.g., `CREDENTIAL_PARAM_NAMES`).

**Sources:** [tests/tools/test_tool_selection_contracts.py:8-58]()

---

## 4. Observability: Tracing, Logging & Rendering

Tracing and logging provide comprehensive visibility into ReAct loops, tool executions, and rendering pipelines.

### 4.1 Tracing and Spans
Agent turns and tool invocations are instrumented using `@traceable` or OpenTelemetry component spans (`component_span`) to capture execution latency and telemetry [tools/system/python_execution_tool/__init__.py:14-145]().
*   **Span Attributes**: Include session IDs, tool names, execution durations, and token usage counts.
*   **Outbound Metrics**: Export metrics covering LLM token consumption per provider, tool success rates, and sandbox execution resource usage.

### 4.2 Natural Language to Code Entity Bridge: Observability Pipeline
The following diagram connects abstract observability concepts to concrete code modules.

**Observability & Telemetry Architecture**
```mermaid
graph TD
    subgraph NaturalLanguage["Observability Concepts"]
        A["Agent Turn Execution"] --> B["Tool Error Reporting"]
        B --> C["Outbound Metrics & Traces"]
    end

    subgraph CodeEntities["Code Entity Space"]
        D["component_span \n [infrastructure/observability/trace/spans.py]"] --> E["report_run_error \n [tests/tools/test_telemetry.py]"]
        E --> F["CapturedSentryEvent \n [tests/tools/test_telemetry.py]"]
        G["Analytics Queue \n [infrastructure/analytics/]"] --> H["Sandbox Metrics \n [infrastructure/safety/sandbox/runner.py]"]
    end

    A -.-> D
    B -.-> E
    C -.-> G
```
**Sources:** [tools/system/python_execution_tool/__init__.py:14-145](), [tests/tools/test_telemetry.py:32-40](), [infrastructure/safety/sandbox/runner.py:17-18]()

---

## 5. Runtime Metadata & Execution Context

Runtime metadata supplies environmental facts to the agent and sandboxed scripts without requiring redundant introspection tools.

### 5.1 Static and Live Fact Keys
Runtime facts are categorized into static and live keys (`STATIC_FACT_KEYS`, `LIVE_FACT_KEYS`) [tools/system/python_execution_tool/__init__.py:7-11]() and exposed via `inputs['opensre_runtime']`:
*   **Static Facts**: Interpreter version, host architecture, operating system release, and installation package source.
*   **Live Facts**: Current process ID (PID), memory consumption, disk usage statistics, active tool counts, and pod/hostname identifiers.

**Sources:** [tools/system/python_execution_tool/__init__.py:7-11](), [config/runtime_metadata/__init__.py:1-40]()

---

## 6. Summary Table: Safety & Telemetry Entities

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Sandbox Runner** | `run_python_sandbox` | Subprocess isolation and security preamble injection. [infrastructure/safety/sandbox/runner.py:16-21]() |
| **Python Tool** | `PythonExecutionTool` | Agent-facing interface for sandboxed Python execution. [tools/system/python_execution_tool/__init__.py:30-33]() |
| **Config Validation** | `StrictConfigModel` | Pydantic-based configuration validation preventing insecure parameters. [integrations/config_models.py:16-17]() |
| **Credential Safety** | `CREDENTIAL_PARAM_NAMES` | Blocklist of parameters restricted from LLM visibility. [tests/tools/test_tool_selection_contracts.py:16-58]() |
| **Telemetry Mock** | `CapturedSentryEvent` | Test fixture capturing Sentry exceptions and scope tags offline. [tests/tools/test_telemetry.py:32-40]() |

**Sources:** [infrastructure/safety/sandbox/runner.py:1-250](), [tools/system/python_execution_tool/__init__.py:1-163](), [tests/tools/test_telemetry.py:1-100]()

---

# Page: File Storage & Remote Sync

# File Storage & Remote Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/gitlab.py](config/constants/gitlab.py)
- [config/constants/groundcover.py](config/constants/groundcover.py)
- [config/constants/vercel.py](config/constants/vercel.py)
- [core/agent_harness/session/persistence/contracts.py](core/agent_harness/session/persistence/contracts.py)
- [core/agent_harness/session/persistence/jsonl_repo.py](core/agent_harness/session/persistence/jsonl_repo.py)
- [core/agent_harness/session/persistence/jsonl_store.py](core/agent_harness/session/persistence/jsonl_store.py)
- [core/agent_harness/session/persistence/memory.py](core/agent_harness/session/persistence/memory.py)
- [integrations/github/tools/ci_repair_run/root_cause.py](integrations/github/tools/ci_repair_run/root_cause.py)
- [integrations/groundcover/__init__.py](integrations/groundcover/__init__.py)
- [integrations/groundcover/config.py](integrations/groundcover/config.py)
- [integrations/groundcover/setup.py](integrations/groundcover/setup.py)
- [integrations/vercel/client.py](integrations/vercel/client.py)
- [integrations/yandex_cloud/availability.py](integrations/yandex_cloud/availability.py)
- [integrations/yandex_cloud/logging_client.py](integrations/yandex_cloud/logging_client.py)
- [integrations/yandex_cloud/monitoring_client.py](integrations/yandex_cloud/monitoring_client.py)
- [integrations/yandex_cloud/rest_client.py](integrations/yandex_cloud/rest_client.py)
- [surfaces/cli/commands/remote_sync.py](surfaces/cli/commands/remote_sync.py)
- [surfaces/cli/wizard/components.py](surfaces/cli/wizard/components.py)
- [surfaces/cli/wizard/probes.py](surfaces/cli/wizard/probes.py)
- [surfaces/interactive_shell/command_registry/dispatch.py](surfaces/interactive_shell/command_registry/dispatch.py)
- [surfaces/interactive_shell/command_registry/remote_sync_cmds.py](surfaces/interactive_shell/command_registry/remote_sync_cmds.py)
- [surfaces/interactive_shell/command_registry/session_cmds/__init__.py](surfaces/interactive_shell/command_registry/session_cmds/__init__.py)
- [surfaces/interactive_shell/command_registry/session_cmds/lifecycle.py](surfaces/interactive_shell/command_registry/session_cmds/lifecycle.py)
- [tests/cli/test_gateway_remote_sync.py](tests/cli/test_gateway_remote_sync.py)
- [tests/cli/test_remote_sync_command.py](tests/cli/test_remote_sync_command.py)
- [tests/core/agent_harness/session/_lock_soak_worker.py](tests/core/agent_harness/session/_lock_soak_worker.py)
- [tests/core/agent_harness/session/test_jsonl_store_lock_soak.py](tests/core/agent_harness/session/test_jsonl_store_lock_soak.py)
- [tests/filestorage/test_bucket_exposure.py](tests/filestorage/test_bucket_exposure.py)
- [tests/filestorage/test_exclusions.py](tests/filestorage/test_exclusions.py)
- [tests/filestorage/test_remote_sync.py](tests/filestorage/test_remote_sync.py)
- [tests/filestorage/test_service_and_registry.py](tests/filestorage/test_service_and_registry.py)
- [tests/integrations/test_groundcover_integration.py](tests/integrations/test_groundcover_integration.py)
- [tests/integrations/vercel/test_client.py](tests/integrations/vercel/test_client.py)
- [tests/interactive_shell/sessions/test_store.py](tests/interactive_shell/sessions/test_store.py)
- [tests/interactive_shell/test_remote_sync_cmds.py](tests/interactive_shell/test_remote_sync_cmds.py)

</details>



## Purpose & Scope

The `infrastructure/filestorage` subsystem provides robust object-store abstraction and remote synchronization for OpenSRE session artifacts, logs, and persistent memory [tests/filestorage/test_remote_sync.py:1-6](). It allows users to mirror their local `.opensre/sessions/` and `.opensre/memory/` directories to remote object stores (such as Amazon S3, Vercel Blob, or local/custom backends) while strictly enforcing security boundaries that prevent sensitive credentials from leaving the host machine [tests/filestorage/test_remote_sync.py:1-6]().

---

## 1. Provider Architecture & Registry

The file storage subsystem decouples storage operations from specific cloud providers via a dynamic provider registry and object store protocol [tests/filestorage/test_service_and_registry.py:31-40](). 

- **Built-in Providers**: OpenSRE includes built-in integrations for S3-compatible object stores, Vercel Blob/REST storage (`integrations/vercel/client.py:1-25]`), and local file-system mirrors.
- **Provider Registry**: Managed via `infrastructure/filestorage/providers/registry.py`, providers register their factory functions to build concrete object store instances (`build_object_store`) [tests/filestorage/test_service_and_registry.py:31-40]().
- **Configuration Models**: Remote sync configuration parameters (provider name, bucket name, key prefix, region, and credentials profile) are loaded via `load_remote_sync_config()` from `infrastructure/filestorage/config.py` [tests/filestorage/test_remote_sync.py:26-36]().

```mermaid
graph TD
    A["UserConfiguration"] -->|load_remote_sync_config| B["RemoteSyncConfig"]
    B -->|provider_name| C["RegistryLookup"]
    C -->|build_object_store| D["ObjectStoreProtocol"]
    D --> E["S3Provider"]
    D --> F["VercelProvider"]
    D --> G["LocalStoreProvider"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: Provider Registry and Object Store Instantiation flow.*

**Sources:**
- `infrastructure/filestorage/config.py`
- `infrastructure/filestorage/providers/registry.py`
- `integrations/vercel/client.py:1-25`
- `tests/filestorage/test_service_and_registry.py:31-40`

---

## 2. Bucket Exposure & Exclusion Rules

To ensure operational security, remote synchronization implements rigorous bucket exposure checks and file exclusion rules [tests/filestorage/test_remote_sync.py:1-6]().

- **Credential Exclusion**: Sensitive configuration files containing API keys or tokens—specifically `integrations.json` and `llm-auth.json`—are explicitly excluded from synchronization [tests/filestorage/test_remote_sync.py:86-90](). Tests use canary assertions (`LEAKED_SECRET`) to guarantee that credential files are never included in uploaded payloads [tests/filestorage/test_remote_sync.py:41-44]().
- **Syncable Paths**: Only designated roots (`SyncRootName.SESSIONS` and `SyncRootName.MEMORY`) are evaluated by `is_syncable()` [tests/filestorage/test_remote_sync.py:94-98, 156-162](). Any root path attempting to encompass the parent home directory raises an `UnsyncablePathError` [tests/filestorage/test_remote_sync.py:164-178]().
- **Bucket Exposure**: The status command checks whether buckets have public ACL exposures (`BucketExposure.PUBLIC`) and emits prominent warnings [surfaces/interactive_shell/command_registry/remote_sync_cmds.py:61-63]().

```mermaid
graph TD
    A["ScanLocalFiles"] --> B["IsSyncableCheck"]
    B -->|Path in sessions or memory| C["AllowedForSync"]
    B -->|Path matches integrations.json or llm-auth.json| D["ExcludedSecurityBlock"]
    D -->|Never uploaded| E["SecureLocalRetention"]
    C --> F["EnginePushPipeline"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 2: Security exclusion flow verifying credential isolation during sync scan.*

**Sources:**
- `tests/filestorage/test_remote_sync.py:1-182`
- `infrastructure/filestorage/syncable.py`
- `surfaces/interactive_shell/command_registry/remote_sync_cmds.py:61-73`

---

## 3. Remote-Sync Push/Pull Flow

The synchronization engine (`infrastructure/filestorage/engine.py`) orchestrates bidirectional transfer between local sync roots and remote object stores (`push()`, `pull()`, and composite `run_sync()`) [tests/filestorage/test_remote_sync.py:28-36]().

- **Operations**: `run_remote_sync()` coordinates pulling remote changes first, followed by pushing local modifications [surfaces/cli/commands/remote_sync.py:66-68]().
- **Progress Tracking**: Progress callbacks (`ProgressCallback`, `SyncProgress`) report detailed byte counts, file keys, and transfer direction (`SyncDirection.PUSH` or `SyncDirection.PULL`) to terminal UI progress bars [tests/filestorage/test_remote_sync.py:28-36](), [surfaces/interactive_shell/command_registry/remote_sync_cmds.py:91-106]().
- **Dry-Run Mode**: Supports previewing file transfers without modifying local or remote object states (`dry_run=True`) [surfaces/cli/commands/remote_sync.py:60]().

**Sources:**
- `infrastructure/filestorage/engine.py`
- `infrastructure/filestorage/operations.py`
- `surfaces/cli/commands/remote_sync.py:57-83`

---

## 4. CLI & Interactive Shell Surfaces

Remote synchronization is fully exposed across both command-line interfaces and interactive REPL slash commands.

- **CLI Surface**: Managed by Click in `surfaces/cli/commands/remote_sync.py`, supporting subcommands `status`, `sync`, and `setup` [surfaces/cli/commands/remote_sync.py:36-174](). An automatic background exit hook (`run_remote_sync_on_exit`) can trigger sync operations on session termination [surfaces/cli/commands/remote_sync.py:85-107]().
- **Interactive Shell Slash Commands**: Managed in `surfaces/interactive_shell/command_registry/remote_sync_cmds.py` via `/remote-sync` [surfaces/interactive_shell/command_registry/remote_sync_cmds.py:1-32](). It supports argument flags such as `--pull-only`, `--push-only`, and `--dry-run`, rendering real-time progress bars via `rich.progress` [surfaces/interactive_shell/command_registry/remote_sync_cmds.py:77-113]().

```mermaid
graph TD
    A["UserCommand"] -->|opensre remote-sync| B["remote_sync_command surfaces/cli/commands/remote_sync.py"]
    A -->|/remote-sync| C["_cmd_remote_sync surfaces/interactive_shell/command_registry/remote_sync_cmds.py"]
    B --> D["run_remote_sync infrastructure/filestorage/operations.py"]
    C --> D
    D --> E["run_sync infrastructure/filestorage/engine.py"]
    E --> F["ObjectStoreProtocol"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 3: Unified command routing from CLI and REPL surfaces into the filestorage engine.*

**Sources:**
- `surfaces/cli/commands/remote_sync.py:1-267`
- `surfaces/interactive_shell/command_registry/remote_sync_cmds.py:1-234`

---

# Page: Packaging & Deployment

# Packaging & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.deploy.example](.env.deploy.example)
- [DEPLOYMENT.md](DEPLOYMENT.md)
- [Dockerfile](Dockerfile)
- [bootstrap/frozen_ca_bundle.py](bootstrap/frozen_ca_bundle.py)
- [bootstrap/process.py](bootstrap/process.py)
- [config/constants/tls.py](config/constants/tls.py)
- [gateway/tests/runtime/test_scheduler_hosting.py](gateway/tests/runtime/test_scheduler_hosting.py)
- [infrastructure/deployment/packaging/release_manifest.py](infrastructure/deployment/packaging/release_manifest.py)
- [infrastructure/scheduling/scheduler/reload_signal.py](infrastructure/scheduling/scheduler/reload_signal.py)
- [integrations/github/tools/ci_repair_loop/credentials.py](integrations/github/tools/ci_repair_loop/credentials.py)
- [opensre.spec](opensre.spec)
- [surfaces/cli/commands/package_smoke.py](surfaces/cli/commands/package_smoke.py)
- [tests/bootstrap/test_frozen_ca_bundle.py](tests/bootstrap/test_frozen_ca_bundle.py)
- [tests/bootstrap/test_process.py](tests/bootstrap/test_process.py)
- [tests/cli/test_package_smoke.py](tests/cli/test_package_smoke.py)
- [tests/integrations/github/test_ci_repair_loop_credentials.py](tests/integrations/github/test_ci_repair_loop_credentials.py)
- [tests/packaging/test_frozen_entrypoint.py](tests/packaging/test_frozen_entrypoint.py)
- [tests/packaging/test_release_manifest.py](tests/packaging/test_release_manifest.py)

</details>



This section covers OpenSRE's packaging, release manifests, frozen binary compilation via PyInstaller, containerization (`Dockerfile`), EC2 deployment workflows, and infrastructure distribution assets.

## PyInstaller Packaging & Release Manifest

OpenSRE distributes standalone binaries compiled using PyInstaller [opensre.spec:1-123](). Because OpenSRE relies on dynamic discovery of tools, integration verifiers, and CLI command modules (`COMMAND_SPECS`), standard static dependency analyzers cannot automatically detect all required imports and data files [infrastructure/deployment/packaging/release_manifest.py:7-15]().

The build is governed by `opensre.spec` [opensre.spec:1-123]() in conjunction with `infrastructure/deployment/packaging/release_manifest.py` [infrastructure/deployment/packaging/release_manifest.py:1-105]().

### Key Functions and Modules
- **`runtime_hidden_imports(repo_root)`**: Walks source directories for dynamic packages (`integrations`, `surfaces.cli.commands`, `surfaces.interactive_shell`, `tools`), excluding test files and cache directories, to generate the `hiddenimports` list for PyInstaller without executing application code [infrastructure/deployment/packaging/release_manifest.py:37-59]().
- **`required_skill_files(repo_root)`**: Gathers built-in action skills (`SKILL.md`), loop templates, workflow guidance, scripts, and runtime data files (such as `integrations/yandex_cloud/api_index.json`) [infrastructure/deployment/packaging/release_manifest.py:62-70]().
- **`skill_data_entries(repo_root)`**: Converts required skill files into PyInstaller `datas` tuples preserving relative paths [infrastructure/deployment/packaging/release_manifest.py:73-78]().
- **`infrastructure_data_entries(repo_root)`**: Recursively collects files under `infrastructure/` while omitting non-Python or excluded trees like the Cloudflare install proxy [infrastructure/deployment/packaging/release_manifest.py:81-97]().
- **Tool Descriptor Index Basking**: At build time, `opensre.spec` executes `dump_descriptor_index()` to bake `tools/descriptor_index.json` into the binary data bundle [opensre.spec:39-47](). This avoids importing ~1,900 vendor tool modules on the first turn [opensre.spec:33-36]().

**PyInstaller Release Pipeline Architecture**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        REL["Release Build Pipeline"]
        MANIFEST["Release Manifest"]
        SPEC["PyInstaller Spec File"]
    end

    subgraph "Code_Entity_Space"
        MANIFEST_PY["infrastructure/deployment/packaging/release_manifest.py"]
        SPEC_FILE["opensre.spec"]
        SMOKE["surfaces/cli/commands/package_smoke.py"]
        CA_BUNDLE["bootstrap/frozen_ca_bundle.py"]
    end

    REL --> SPEC_FILE
    SPEC_FILE --> MANIFEST_PY
    MANIFEST_PY -->|runtime_hidden_imports| SPEC_FILE
    MANIFEST_PY -->|skill_data_entries| SPEC_FILE
    SPEC_FILE --> SMOKE
    SMOKE --> CA_BUNDLE
```
Sources: [opensre.spec:1-123](), [infrastructure/deployment/packaging/release_manifest.py:37-97](), [surfaces/cli/commands/package_smoke.py:86-148](), [bootstrap/frozen_ca_bundle.py:20-45]()

---

## Frozen Binary Boot, CA Bundles & Package Smoke

Frozen binaries operate in restricted environments where system CA files may not match compile-time assumptions or may be absent entirely (especially on macOS or containers).

### CA Certificate Fallback (`bootstrap/frozen_ca_bundle.py`)
- **`use_bundled_ca_certificates()`**: Automatically checks whether OpenSSL's default CA file exists and is valid [bootstrap/frozen_ca_bundle.py:20-44](). If the system CA path is missing or points to a non-existent file (e.g., Homebrew paths on macOS), it points `SSL_CERT_FILE` to `certifi`'s bundled CA store [bootstrap/frozen_ca_bundle.py:34-44](). User-configured environment overrides (`SSL_CERT_FILE` or `SSL_CERT_DIR`) are respected and never overridden [bootstrap/frozen_ca_bundle.py:32-33]().

### Release Smoke Testing (`surfaces/cli/commands/package_smoke.py`)
- **`package_smoke_command()`**: Implements the hidden CLI command `opensre _package-smoke` [surfaces/cli/commands/package_smoke.py:86-148]().
- Validates that essential tools (`call_x_tool`, `execute_python_code`, etc.), action skills, integration verifiers, and baked descriptor indexes are fully present and loadable in frozen artifacts [surfaces/cli/commands/package_smoke.py:18-43, 97-124]().
- Fails closed if CA certificates or baked descriptor indices are missing in frozen mode [surfaces/cli/commands/package_smoke.py:97-102, 125-136]().

Sources: [bootstrap/frozen_ca_bundle.py:20-45](), [surfaces/cli/commands/package_smoke.py:86-148](), [tests/cli/test_package_smoke.py:26-118]()

---

## Container Image & Dockerfile Architecture

OpenSRE provides a unified container image defined in `Dockerfile` [Dockerfile:1-96](). The image packages the runtime toolchain (git, GitHub CLI, Node.js, and Codex CLI) alongside a non-root supervisor user [Dockerfile:2-5, 29-75]().

### Runtime Modes via `MODE`
The container supports three primary runtime modes determined by the `MODE` environment variable [Dockerfile:7-11]:
1. **`MODE=web`**: Runs the FastAPI web application on port 8000, serving health checks, alerts, and asynchronous investigations [Dockerfile:8, 76-88]().
2. **`MODE=gateway`**: Runs the two-way messaging gateway (Slack Socket Mode and Telegram polling) via outbound long-polling [Dockerfile:9, 87]().
3. **`MODE=scheduler`**: Runs a dedicated cron and loop scheduler worker daemon [Dockerfile:10]().

**Container & Deployment Runtime Architecture**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        DOCKER["Docker Container Image"]
        EC2["EC2 AMI + systemd Gateway"]
        MODES["Runtime Modes"]
    end

    subgraph "Code_Entity_Space"
        DF["Dockerfile"]
        DEP["DEPLOYMENT.md"]
        ENTRY["infrastructure/deployment/container/entrypoint.py"]
        PROC["bootstrap/process.py"]
    end

    MODES -->|MODE=web| DF
    MODES -->|MODE=gateway| DF
    DF --> ENTRY
    ENTRY --> PROC
    EC2 --> DEP
```
Sources: [Dockerfile:1-96](), [DEPLOYMENT.md:1-126](), [bootstrap/process.py:38-140]()

---

## EC2 Deployment Assets & Guidance

OpenSRE provides deployment assets for running the Telegram messaging gateway directly on AWS EC2 as a `systemd` service without Docker [DEPLOYMENT.md:16-22]().

### Gateway Deploy (AMI + systemd)
- **Bake Step**: Running `make build-gateway-image` creates a pre-baked AMI with OpenSRE installed [DEPLOYMENT.md:36-37]().
- **Deployment**: Running `make deploy-gateway` launches an instance from the AMI [DEPLOYMENT.md:39-40]().
- **Management**: Instances are inspected and managed via AWS SSM session manager (`aws ssm start-session`) and controlled via systemd (`sudo systemctl status opensre-gateway`) [DEPLOYMENT.md:55-61]().
- **Direct Deploy**: Alternatively, `make install-gateway-on-new-server` installs OpenSRE inline on a fresh EC2 instance via SSM without a prior bake step [DEPLOYMENT.md:74-81]().

Sources: [DEPLOYMENT.md:1-83]()

---

## Infrastructure Exclusions & Cloudflare Install Proxy

The packaging subsystem explicitly excludes non-Python deployment trees that are operated independently from the core codebase:
- **Cloudflare Install Proxy**: Located at `infrastructure/deployment/cloudflare_install_proxy`, this worker is deployed separately via `wrangler` and is excluded from PyInstaller artifacts and container images via `_INFRASTRUCTURE_DATA_EXCLUSIONS` in `release_manifest.py` [infrastructure/deployment/packaging/release_manifest.py:23-26, 88-96]().

Sources: [infrastructure/deployment/packaging/release_manifest.py:23-26, 81-97](), [tests/packaging/test_release_manifest.py:113-138]()

---

# Page: Testing & CI

# Testing & CI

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
- [docs/good-first-issues/README.md](docs/good-first-issues/README.md)
- [infrastructure/deployment/packaging/sync_release_version.py](infrastructure/deployment/packaging/sync_release_version.py)
- [mypy.ini](mypy.ini)
- [pyproject.toml](pyproject.toml)
- [pytest.ini](pytest.ini)
- [ruff.toml](ruff.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/packaging/test_sync_release_version.py](tests/packaging/test_sync_release_version.py)
- [tests/quality/test_pytest_duplicate_module_collection.py](tests/quality/test_pytest_duplicate_module_collection.py)
- [tests/shared/infrastructure_sdk/outputs/tracer-lambda.json](tests/shared/infrastructure_sdk/outputs/tracer-lambda.json)
- [tests/shared/infrastructure_sdk/outputs/tracer-prefect-ecs.json](tests/shared/infrastructure_sdk/outputs/tracer-prefect-ecs.json)
- [tests/shared/infrastructure_sdk/resources/lambda_.py](tests/shared/infrastructure_sdk/resources/lambda_.py)
- [tests/shared/test_surface_border.py](tests/shared/test_surface_border.py)
- [tests/utils/alert_factory/__init__.py](tests/utils/alert_factory/__init__.py)
- [tests/utils/alert_factory/factory.py](tests/utils/alert_factory/factory.py)
- [tests/utils/alert_factory/factory_test.py](tests/utils/alert_factory/factory_test.py)
- [tests/utils/alert_factory/formatters/__init__.py](tests/utils/alert_factory/formatters/__init__.py)
- [tests/utils/alert_factory/formatters/grafana.py](tests/utils/alert_factory/formatters/grafana.py)
- [tests/utils/alert_factory/intent.py](tests/utils/alert_factory/intent.py)
- [tests/utils/conftest.py](tests/utils/conftest.py)
- [uv.lock](uv.lock)

</details>



This page provides a high-level overview of the OpenSRE project's testing infrastructure and continuous integration (CI) pipeline. The goal is to ensure the reliability, correctness, and performance of the AI SRE agent across various scenarios, from unit-level validation to end-to-end simulations against live infrastructure.

The testing strategy is organized into distinct tiers, each serving a specific purpose, and is tightly integrated with GitHub Actions for automated validation.

## Test Suite Organization & Fixtures

The OpenSRE test suite is structured to provide comprehensive coverage, ranging from isolated unit tests to complex end-to-end scenarios. Tests are organized mirroring the source code structure where appropriate, and `conftest.py` files provide shared fixtures and utilities.

Key aspects of the test suite include:
*   **`tests/` layout by area**: Tests for `surfaces/cli/` are found in `tests/cli/`, and so on, ensuring a clear mapping between source code and its corresponding tests [CONTRIBUTING.md:117-118]().
*   **`conftest` fixtures**: Shared pytest fixtures are defined in `tests/conftest.py` to provide consistent test environments and resources, such as isolated home directories for tests [tests/conftest.py:87-138]().
*   **Alert Factory**: The `tests/utils/alert_factory/factory.py` module provides a programmatic way to create complex alert intents, which are crucial for testing the agent's ability to process and respond to various incident scenarios [tests/utils/alert_factory/factory.py:1-20]().
*   **Infrastructure SDK Resources**: Tests leverage the Infrastructure SDK to manage and interact with simulated or real cloud resources, ensuring that the agent's interactions with external systems are robust.
*   **Quality Tests**: These include checks for umbrella names, duplicate module collection, and border tests to enforce architectural boundaries.
*   **Border Tests**: `tests/shared/test_surface_border.py` specifically validates import boundaries, ensuring that modules adhere to the defined architectural layers [tests/shared/test_surface_border.py:1-10]().
*   **E2E Suites**: Comprehensive end-to-end tests cover critical functionalities like installation, quickstart flows, Grafana validation, and integrations with various tools (Tempo, Trello, Posthog). These often involve setting up and tearing down live infrastructure.
*   **Benchmarks**: Dedicated benchmarks evaluate the performance and accuracy of the agent, particularly its LLM interactions and tool-calling capabilities.

For a detailed breakdown of the test suite organization and available fixtures, see [Test Suite Organization & Fixtures](#10.1).

Sources: [CONTRIBUTING.md:117-118](), [tests/conftest.py:87-138](), [tests/utils/alert_factory/factory.py:1-20](), [tests/shared/test_surface_border.py:1-10]()

## GitHub Actions Workflows & Sharding

The continuous integration (CI) process for OpenSRE is managed through GitHub Actions, defined primarily in `.github/workflows/ci.yml`. This pipeline automates testing, quality checks, and release processes.

Key features of the CI pipeline include:
*   **`ci.yml` jobs**: The main CI workflow orchestrates various jobs, including static analysis (`quality-static`), type checking (`quality-typecheck`), and parallelized test execution (`test`) [.github/workflows/ci.yml:28-117]().
*   **Duration-balanced sharding**: To optimize test execution time, tests are sharded across multiple GitHub Actions runners. This sharding is dynamically balanced based on historical test durations, recorded in `pytest-file-durations.json`, and managed by `tests/ci_sharding.py` [.github/workflows/ci.yml:118-183]().
*   **Test scope rules**: The CI defines rules for which tests are run based on changes in a pull request, allowing for faster feedback loops. The `test-scope` Makefile target helps developers run only affected tests locally [Makefile:114-117]().
*   **Windows CI labels**: While the primary CI runs on Ubuntu, specific tests can be triggered on Windows runners using the `ci:windows` label, providing platform-specific validation [SETUP.md:32-33]().
*   **Release and release-safety workflows**: Separate workflows handle the release process, including building Python distributions and binaries, and ensuring the safety and integrity of releases [.github/workflows/release.yml:1-197]().
*   **CodeQL**: Static analysis for security vulnerabilities and code quality is performed using CodeQL, running after merges to `main` and on a weekly schedule [CI.md:61-68]().
*   **Installer canary**: Automated checks validate the integrity and functionality of the installer.
*   **Telemetry integrity**: Tests ensure that telemetry data is correctly captured and transmitted.
*   **PR automation scripts and templates**: Scripts and templates are used to automate aspects of the pull request workflow, including checks and reviews.
*   **Pre-commit config**: Local pre-commit hooks are installed via `make install-hooks` to enforce code quality standards before commits are pushed [Makefile:175-176]().

For a deeper dive into the GitHub Actions workflows and test sharding mechanisms, see [GitHub Actions Workflows & Sharding](#10.2).

### CI Pipeline Overview

The following diagram illustrates the high-level flow of the CI pipeline, showing how different checks and test stages are orchestrated.

```mermaid
graph TD
    A[Push or Pull Request] --> B{Detect Source Changes};

    subgraph "Static Analysis & Type Checking"
        B -- "Source Changed" --> C[Install uv & Python];
        C --> D[Run Quality Static Checks];
        C --> E[Run Quality Type Checks];
    end

    subgraph "Test Execution"
        E --> F[Install Dependencies (dev extra)];
        F --> G[Report Pytest Timing Snapshot Health];
        G --> H[Test Sharding (ci_sharding.py)];
        H -- "Distribute Tests" --> I(Test Job: tools-runtime-1);
        H -- "Distribute Tests" --> J(Test Job: cli-runtime-1);
        H -- "Distribute Tests" --> K(Test Job: integrations-and-misc-1);
        H -- "Distribute Tests" --> L(Test Job: ...);
    end

    subgraph "Release & Security"
        M[CI Workflow Completed] --> N{Release Workflow Triggered};
        N -- "Success on main" --> O[Prepare Release Metadata];
        O --> P[Verify Release (Lint, Typecheck, Smoke Tests)];
        P --> Q[Build Python Distribution];
        P --> R[Build Binaries (PyInstaller)];
        M --> S[CodeQL Analysis];
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [.github/workflows/ci.yml:28-183](), [SETUP.md:32-33](), [Makefile:114-117](), [Makefile:175-176](), [.github/workflows/release.yml:1-197](), [CI.md:61-68]()

### Test Scope and Execution

The `Makefile` provides several targets for running tests, allowing developers to focus on specific areas or run the full suite.

```mermaid
graph TD
    subgraph "Local Development"
        A[make install] --> B[uv sync --frozen --extra dev];
        B --> C[make lint];
        C --> D[make format-check];
        D --> E[make typecheck];
        E --> F[make test-cov];
        F --> G[make test-scope];
        G -- "Affected files" --> H[pytest tests/cli/test_.py];
        G -- "Affected files" --> I[pytest tests/tools/ -k "test_registry"];
    end

    subgraph "CI/CD"
        J[make test-full] --> K[pytest -v];
        J --> L[make test-cov];
        L -- "Coverage report" --> M[pytest -n auto --cov=...];
        J --> N[make test-cli-smoke];
        N --> O[pytest tests/cli/test_smoke.py];
        J --> P[make test-grafana];
        P --> Q[pytest tests/e2e/grafana_validation/test_grafana_cloud_queries.py];
    end
```
Sources: [Makefile:103-127](), [CONTRIBUTING.md:127-143]()

---

# Page: Test Suite Organization & Fixtures

# Test Suite Organization & Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/slack.py](config/constants/slack.py)
- [gateway/transports/slack/transport/socket_mode/heartbeat.py](gateway/transports/slack/transport/socket_mode/heartbeat.py)
- [infrastructure/process/__init__.py](infrastructure/process/__init__.py)
- [infrastructure/process/runtime_flags.py](infrastructure/process/runtime_flags.py)
- [infrastructure/scheduling/scheduler/credentials.py](infrastructure/scheduling/scheduler/credentials.py)
- [integrations/discord/delivery.py](integrations/discord/delivery.py)
- [integrations/slack/delivery.py](integrations/slack/delivery.py)
- [integrations/telegram/delivery.py](integrations/telegram/delivery.py)
- [integrations/twilio/delivery.py](integrations/twilio/delivery.py)
- [integrations/whatsapp/delivery.py](integrations/whatsapp/delivery.py)
- [surfaces/cli/runtime_flags.py](surfaces/cli/runtime_flags.py)
- [tests/cli/test_context.py](tests/cli/test_context.py)
- [tests/cli/test_smoke.py](tests/cli/test_smoke.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integrations/test_verify.py](tests/integrations/test_verify.py)
- [tests/shared/infrastructure_sdk/outputs/tracer-lambda.json](tests/shared/infrastructure_sdk/outputs/tracer-lambda.json)
- [tests/shared/infrastructure_sdk/outputs/tracer-prefect-ecs.json](tests/shared/infrastructure_sdk/outputs/tracer-prefect-ecs.json)
- [tests/shared/infrastructure_sdk/resources/lambda_.py](tests/shared/infrastructure_sdk/resources/lambda_.py)
- [tests/utils/alert_factory/__init__.py](tests/utils/alert_factory/__init__.py)
- [tests/utils/alert_factory/factory.py](tests/utils/alert_factory/factory.py)
- [tests/utils/alert_factory/factory_test.py](tests/utils/alert_factory/factory_test.py)
- [tests/utils/alert_factory/formatters/__init__.py](tests/utils/alert_factory/formatters/__init__.py)
- [tests/utils/alert_factory/formatters/grafana.py](tests/utils/alert_factory/formatters/grafana.py)
- [tests/utils/alert_factory/intent.py](tests/utils/alert_factory/intent.py)
- [tests/utils/conftest.py](tests/utils/conftest.py)
- [tests/utils/test_delivery_errors.py](tests/utils/test_delivery_errors.py)
- [tests/utils/test_delivery_transport.py](tests/utils/test_delivery_transport.py)
- [tests/utils/test_discord_delivery.py](tests/utils/test_discord_delivery.py)
- [tests/utils/test_slack_delivery.py](tests/utils/test_slack_delivery.py)
- [tests/utils/test_telegram_delivery.py](tests/utils/test_telegram_delivery.py)
- [tests/utils/test_twilio_delivery.py](tests/utils/test_twilio_delivery.py)
- [tests/utils/test_whatsapp_delivery.py](tests/utils/test_whatsapp_delivery.py)

</details>



This page details the organization, configuration, and testing architecture of the OpenSRE test suite under the `tests/` directory. It covers test layout by functional area, global `conftest.py` isolation fixtures, the Alert Factory, Infrastructure SDK shared resources, quality and border validation checks, E2E validation suites, and benchmark tracking.

---

## Test Directory Layout by Area

The test suite is organized into distinct functional subdirectories reflecting the package tier architecture of the core codebase:

*   `tests/cli/`: Validates Click CLI commands, options, runtime flag synchronization [ tests/cli/test_context.py:1-114 ](), and interactive shell smoke tests [ tests/cli/test_smoke.py:1-209 ]().
*   `tests/integrations/`: Verifies vendor integration configs, effective credential resolution [ tests/integrations/test_verify.py:53-82 ](), and platform-specific probes.
*   `tests/utils/`: Contains helpers, formatters, and unit tests for delivery transports (Slack [ tests/utils/test_slack_delivery.py:1-223 ](), Discord [ tests/utils/test_discord_delivery.py:1-406 ](), Telegram [ tests/utils/test_telegram_delivery.py:1-495 ]()), and the Alert Factory [ tests/utils/alert_factory/factory_test.py:1-137 ]().
*   `tests/shared/`: Reusable fixtures, mock definitions, and Infrastructure SDK definitions (`tests/shared/infrastructure_sdk/`).
*   `tests/e2e/`: Full end-to-end integration flows simulating multi-service investigations and cloud infrastructure faults.

**Sources**: [ tests/cli/test_context.py:1-114 ](), [ tests/cli/test_smoke.py:1-209 ](), [ tests/integrations/test_verify.py:53-82 ](), [ tests/utils/alert_factory/factory_test.py:1-137 ]()

---

## Root Pytest Configuration & Conftest Fixtures

Global test setup and state isolation are coordinated by `tests/conftest.py`. It configures environment overrides, Sentry disabling, telemetry suppression [ tests/conftest.py:21-45 ](), and strict fixture-level isolation to prevent state leakage across parallel `pytest-xdist` workers.

```mermaid
graph TD
    subgraph "Test_Execution_Boundary"
        [pytest_configure] -->| "loads_.env" | [Env_Setup]
        [pytest_configure] -->| "disables_sentry" | [Sentry_Off]
        [pytest_configure] -->| "suppresses_telemetry" | [Telemetry_Off]
    end

    subgraph "Fixture_Isolation_Scope"
        [_isolate_session_trace_store] -->| "restores" | [TraceStore]
        [_isolate_observation_sink] -->| "restores" | [ObservationSink]
        [_restore_os_environ] -->| "snapshots" | [EnvironmentVariables]
        [_disable_system_keyring] -->| "enables" | [EnvOnlyMode]
        [_isolate_opensre_home_files] -->| "redirects" | [TmpPathHome]
    end

    [Env_Setup] --> [_restore_os_environ]
    [Sentry_Off] --> [_isolate_opensre_home_files]
```
**Sources**: [ tests/conftest.py:1-179 ]()

### Key Isolation Fixtures
*   `_isolate_session_trace_store`: Backs up and restores the process-global session trace store to avoid sidecar leaks into assertions [ tests/conftest.py:52-68 ]().
*   `_isolate_observation_sink`: Preserves process-global LLM observation sinks across test runs [ tests/conftest.py:70-81 ]().
*   `_restore_os_environ`: Snapshots and restores `os.environ` around every test to contain provider key mutations (such as `sync_provider_env` popping foreign API keys) [ tests/conftest.py:83-108 ]().
*   `_disable_system_keyring`: Forces `OPENSRE_DISABLE_KEYRING=1` for unit tests, preventing accidental writes to real developer keychains [ tests/conftest.py:110-121 ]().
*   `_isolate_opensre_home_files`: Redirects wizard store paths, auth metadata files, and memory directories to `tmp_path` to protect developer configuration records [ tests/conftest.py:123-162 ]().

**Sources**: [ tests/conftest.py:52-179 ]()

---

## The Alert Factory & Intent Pipeline

Located under `tests/utils/alert_factory/`, the Alert Factory generates deterministic failure payloads and intent structures for agent investigation tests.

```mermaid
graph LR
    subgraph "Intent_Definition"
        [AlertIntent] -->| "specifies_pipeline" | [create_alert]
        [AlertIntent] -->| "specifies_severity" | [create_alert]
    end

    subgraph "Formatting_Layer"
        [create_alert] -->| "invokes" | [format_as_grafana]
        [create_alert] -->| "invokes" | [from_pipeline_run]
    end

    subgraph "Delivery_Space"
        [format_as_grafana] -->| "renders_payload" | [JSON_Alert_Stream]
        [JSON_Alert_Stream] -->| "POST" | [OPENSRE_REMOTE_RUN_URL]
    end
```
*   `AlertIntent`: Captures pipeline metadata, run names, statuses, severities, and annotations [ tests/utils/alert_factory/factory_test.py:21-40 ]().
*   `format_as_grafana`: Renders `AlertIntent` into Grafana-compatible webhook alert schemas [ tests/utils/alert_factory/factory_test.py:42-58 ]().
*   `from_pipeline_run`: Generates standardized failure event payloads [ tests/utils/alert_factory/factory_test.py:60-74 ]().
*   `test_fire_alert_to_remote_platform`: Conditionally submits test alerts to a configured remote investigation endpoint when `OPENSRE_REMOTE_RUN_URL` is active [ tests/utils/alert_factory/factory_test.py:93-134 ]().

**Sources**: [ tests/utils/alert_factory/factory_test.py:1-137 ]()

---

## Infrastructure SDK & Shared Resources

The `tests/shared/infrastructure_sdk/` package supplies reusable definitions, cloud resource models, and output fixtures for infrastructure-heavy testing.

*   **Lambda Resources**: Managed via `tests/shared/infrastructure_sdk/resources/lambda_.py` to provision ephemeral serverless testing targets.
*   **Deployment Outputs**: JSON stack output artifacts (e.g., `tracer-prefect-ecs.json` and `tracer-lambda.json`) store dynamic resource ARNs and identifiers for integration testing assertions.

**Sources**: [ tests/shared/infrastructure_sdk/outputs/tracer-prefect-ecs.json:1-5 ](), [ tests/shared/infrastructure_sdk/outputs/tracer-lambda.json:1-5 ]()

---

## Quality, Umbrella & Border Tests

OpenSRE enforces strict static analysis and architectural boundaries during test execution:

*   **Import Boundaries**: `.importlinter.strict` configuration rules enforce package tier layering (preventing lower tiers from importing upper tiers).
*   **Quality & Style Checks**: Enforced via `ruff check`, `ruff format --check`, and type checking with `mypy`.
*   **Duplicate Module Collection**: Quality test suites inspect sys.modules and file paths to catch duplicate module registrations or naming collisions across test packages.
*   **Umbrella Names**: Verifies that test functions and test files adhere to naming conventions that clearly describe the unit or contract under test.

**Sources**: [.github/workflows/ci.yml:27-135]()

---

## End-to-End (E2E) Suites & Integration Validation

End-to-End suites simulate realistic operational failures and verify multi-service integration behavior:

*   **Install & Quickstart Suites**: Exercise shell install scripts, wizard environment setup, and bootstrap sequences [ tests/cli/test_smoke.py:136-158 ]().
*   **Grafana Validation**: Tests metric/log querying, alerting rules, and effective integration resolution [ tests/integrations/test_verify.py:53-82 ]().
*   **Tempo, Trello & PostHog Suites**: Validate distributed tracing integration, issue tracking synchronization, and product telemetry data flows.
*   **Deploy Suites**: Exercise container deployments, release manifests, and remote sync file storage operations.

**Sources**: [ tests/cli/test_smoke.py:136-209 ](), [ tests/integrations/test_verify.py:53-82 ]()

---

## Benchmarks & Performance Suites

Performance validation is integrated into the testing pipeline via execution duration tracking:
*   **Duration-Balanced Sharding**: Uses historical test execution data stored in `pytest-file-durations.json` to balance shard runtime across CI matrix workers.
*   **Turn Benchmarks**: Measures token accounting, prompt assembly latency, and ReAct loop iteration overhead during agent investigation runs.

**Sources**: [ tests/ci_sharding.py:1-10 ]()

---

# Page: GitHub Actions Workflows & Sharding

# GitHub Actions Workflows & Sharding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/improvement.yml](.github/ISSUE_TEMPLATE/improvement.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/actions/detect-source/action.yml](.github/actions/detect-source/action.yml)
- [.github/assets/celebrations/woohoo.gif](.github/assets/celebrations/woohoo.gif)
- [.github/ci/pytest-file-durations.json](.github/ci/pytest-file-durations.json)
- [.github/codeql/codeql-config.yml](.github/codeql/codeql-config.yml)
- [.github/codeql/codeql-pr-config.yml](.github/codeql/codeql-pr-config.yml)
- [.github/scripts/good_first_issue_assign.py](.github/scripts/good_first_issue_assign.py)
- [.github/scripts/merged_pr_celebration_message.py](.github/scripts/merged_pr_celebration_message.py)
- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/celebrate-merged-pr.yml](.github/workflows/celebrate-merged-pr.yml)
- [.github/workflows/ci-labels-windows.yml](.github/workflows/ci-labels-windows.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/good-first-issue-assign.yml](.github/workflows/good-first-issue-assign.yml)
- [.github/workflows/greptile-pr-reminder.yml](.github/workflows/greptile-pr-reminder.yml)
- [.github/workflows/installer-canary.yml](.github/workflows/installer-canary.yml)
- [.github/workflows/pr-size-label.yml](.github/workflows/pr-size-label.yml)
- [.github/workflows/release-safety-scheduled.yml](.github/workflows/release-safety-scheduled.yml)
- [.github/workflows/telemetry-integrity.yml](.github/workflows/telemetry-integrity.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/guides/headless-cli.mdx](docs/guides/headless-cli.mdx)
- [infrastructure/process/_windows_api.py](infrastructure/process/_windows_api.py)
- [infrastructure/process/windows_job.py](infrastructure/process/windows_job.py)
- [tests/ci_sharding.py](tests/ci_sharding.py)
- [tests/core/agent/orchestration/test_agent_actions.py](tests/core/agent/orchestration/test_agent_actions.py)
- [tests/github_ci/test_ci_sharding.py](tests/github_ci/test_ci_sharding.py)
- [tests/github_ci/test_empty_collection_guard.py](tests/github_ci/test_empty_collection_guard.py)
- [tests/github_ci/test_pr_pipeline_slo.py](tests/github_ci/test_pr_pipeline_slo.py)
- [tests/github_ci/test_removed_architecture_references.py](tests/github_ci/test_removed_architecture_references.py)
- [tests/infrastructure/process/test_windows_job.py](tests/infrastructure/process/test_windows_job.py)
- [tests/interactive_shell/shell/test_execution.py](tests/interactive_shell/shell/test_execution.py)
- [tests/interactive_shell/shell/test_execution_windows.py](tests/interactive_shell/shell/test_execution_windows.py)
- [tests/packaging/test_windows_boot_import_safety.py](tests/packaging/test_windows_boot_import_safety.py)
- [tests/quality/test_no_umbrella_names.py](tests/quality/test_no_umbrella_names.py)
- [tests/quality/umbrella_names_allowlist.txt](tests/quality/umbrella_names_allowlist.txt)
- [tests/tools/interactive_shell/test_subprocess_primitives.py](tests/tools/interactive_shell/test_subprocess_primitives.py)
- [tests/tools/selection/__init__.py](tests/tools/selection/__init__.py)
- [tests/tools/selection/test_tool_selection.py](tests/tools/selection/test_tool_selection.py)
- [tests/tools/test_tool_selection_contracts.py](tests/tools/test_tool_selection_contracts.py)
- [tests/utils/skill_workflow.py](tests/utils/skill_workflow.py)
- [tests/utils/tracked_sources.py](tests/utils/tracked_sources.py)
- [tools/interactive_shell/shell/execution.py](tools/interactive_shell/shell/execution.py)
- [tools/interactive_shell/subprocess.py](tools/interactive_shell/subprocess.py)
- [tools/registry_index.py](tools/registry_index.py)

</details>



This page details the GitHub Actions workflows used in the OpenSRE project, focusing on the continuous integration (CI) pipeline defined in `ci.yml`. It covers how tests are sharded for efficiency, the rules governing test scope, specific workflows for Windows CI, release processes, security analysis with CodeQL, installer canary deployments, telemetry integrity checks, and PR automation scripts.

## CI Workflows Overview

The OpenSRE project leverages GitHub Actions for various automated tasks, primarily for continuous integration and delivery. The main CI workflow is `ci.yml`, which orchestrates quality gates and sharded pytest runs. Other important workflows include `ci-labels-windows.yml` for Windows-specific changes, `codeql.yml` for security analysis, and `release.yml` for building and releasing artifacts.

A summary of the key workflows is provided in the `README.md` within the `.github/workflows` directory [`.github/workflows/README.md:1-19`]():

| Workflow | Purpose |
|---|---|
| `ci.yml` | PR/push quality gates and sharded pytest |
| `ci-labels-windows.yml` | Focused Windows CI for native shell/process changes; `ci:windows` also opts into the advisory full suite |
| `codeql.yml` | Full post-merge CodeQL and manual PR-profile benchmarks |
| `greptile-pr-reminder.yml` | Greptile review nudge on PR open |
| `celebrate-merged-pr.yml` | Post-merge celebration comment |
| `good-first-issue-assign.yml` | Auto-assign good first issues |
| `release-safety-scheduled.yml` | Hourly release safety regression check |
| `release.yml` | Release builds and artifacts |
| `installer-canary.yml` | Post-publish canaries for the public install paths (CDN, GitHub release resolution, platform installers) on Linux/macOS/Windows |
| `telemetry-integrity.yml` | Post-merge telemetry identity/login probes in fresh processes on Linux/macOS/Windows and a Linux container |

Sources:
- [.github/workflows/README.md:1-19]()

## Duration-Balanced Test Sharding

The `ci.yml` workflow employs a sophisticated duration-balanced sharding mechanism to distribute pytest runs across multiple parallel jobs, significantly reducing overall CI time. This is achieved using `ci_sharding.py` and historical test durations stored in `pytest-file-durations.json`.

### Sharding Implementation

The `test` job in `ci.yml` uses a strategy matrix with `max-parallel: 23` to run tests concurrently [tests/github_ci/test_pr_pipeline_slo.py:59](). The matrix `include` section defines various shards, each with specific `pytest_paths` and `shard_args` [tests/github_ci/test_pr_pipeline_slo.py:58-60]().

The sharding logic is implemented in `tests/ci_sharding.py`. This script is invoked during the "Pre-partition pytest files" step of the `test` job [tests/github_ci/test_pr_pipeline_slo.py:105-111](). It reads the `pytest-file-durations.json` file, which contains historical execution times for individual test files, to create balanced groups of tests.

The `ci_sharding.py` script supports two main commands:
- `select`: Used by individual CI shards to determine which test files to run based on the sharding configuration.
- `merge`: Used in the `coverage-report` job to combine the timing data from all shards into a single `pytest-file-durations.json` file [tests/github_ci/test_pr_pipeline_slo.py:125-128](). This updated file is then uploaded as an artifact for future runs [tests/github_ci/test_pr_pipeline_slo.py:129-133]().

The `pytest-file-durations.json` file is crucial for this process. It's a JSON object where keys are test file paths and values are their historical execution durations in seconds. This allows `ci_sharding.py` to intelligently group tests to ensure each parallel job takes roughly the same amount of time.

### Test Scope Rules

To prevent accidental omission of tests and ensure all new tests are covered by CI, strict rules are enforced:
- **Existence Check**: Every `pytest_paths` entry specified in the `ci.yml` matrix must correspond to an existing file or directory in the Git tree. Missing paths can cause `pytest-xdist` to collect zero items for an entire shard [tests/github_ci/test_empty_collection_guard.py:114-138]().
- **Coverage Check**: Conversely, every test directory within the `tests/` folder must be covered by at least one CI shard. This prevents new test directories from being added without being included in the CI pipeline [tests/github_ci/test_empty_collection_guard.py:141-175]().
- **Ignored Paths**: Shards can specify `--ignore` arguments to exclude certain test paths. This is used, for example, to prevent `tests/tools/selection` from running in general tool runtime shards, as these tests are specifically run in the `cli-live-agent` shard [tests/github_ci/test_empty_collection_guard.py:178-186]().

#### Diagram: Test Sharding Data Flow

```mermaid
graph TD
    A[ci.yml] --> B{Test Job Strategy Matrix};
    B --> C[Shard Configuration (pytest_paths, shard_args)];
    C --> D[Pre-partition pytest files Step];
    D -- Invokes --> E[tests/ci_sharding.py select];
    E -- Reads --> F[pytest-file-durations.json];
    E -- Outputs --> G[Selected Test Files for Shard];
    G --> H[Run tests Step (pytest -n auto)];
    H -- Generates --> I[Shard Timing Data];
    I --> J[Upload shard timing data Artifact];
    J --> K[coverage-report Job];
    K --> L[Merge pytest timing snapshot Step];
    L -- Invokes --> M[tests/ci_sharding.py merge];
    M -- Reads --> J;
    M -- Updates --> F;
    M -- Outputs --> N[Reviewable pytest timing snapshot Artifact];
```

Sources:
- [.github/ci/pytest-file-durations.json]()
- [.github/workflows/ci.yml]()
- [tests/ci_sharding.py]()
- [tests/github_ci/test_empty_collection_guard.py:114-138]()
- [tests/github_ci/test_empty_collection_guard.py:141-175]()
- [tests/github_ci/test_empty_collection_guard.py:178-186]()
- [tests/github_ci/test_pr_pipeline_slo.py:58-60]()
- [tests/github_ci/test_pr_pipeline_slo.py:59]()
- [tests/github_ci/test_pr_pipeline_slo.py:105-111]()
- [tests/github_ci/test_pr_pipeline_slo.py:125-128]()
- [tests/github_ci/test_pr_pipeline_slo.py:129-133]()

## Windows CI Labels

The `ci-labels-windows.yml` workflow provides focused CI runs for changes affecting native shell and process interactions on Windows [`.github/workflows/ci-labels-windows.yml:1-2`]().

This workflow is triggered on pull request events (opened, synchronize, reopened, labeled, unlabeled) [`.github/workflows/ci-labels-windows.yml:7-9`](). It includes a `windows-scope` job that determines if a full Windows test suite is required or if only specific quality and shell compatibility tests are needed.

The `windows-scope` job checks for two conditions [`.github/workflows/ci-labels-windows.yml:32-53`]():
1. **`ci:windows` label**: If the pull request has the `ci:windows` label, the `full_suite` output is set to `true`. This explicitly opts into the advisory repository-wide Windows test suite.
2. **Windows-sensitive file changes**: It checks if any changed files match specific patterns related to Windows workflows, process infrastructure, or interactive shell components (e.g., `.github/workflows/ci-labels-windows.yml`, `infrastructure/process/`, `tools/interactive_shell/shell/`). If such changes are detected, the `required` output is set to `true`.

Based on these outputs, subsequent jobs like `windows-quality`, `windows-shell`, and `windows-test` are conditionally executed [`.github/workflows/ci-labels-windows.yml:56-57`, `.github/workflows/ci-labels-windows.yml:91-92`, `.github/workflows/ci-labels-windows.yml:128-129`]().
- `windows-quality`: Runs linting, formatting checks, and type checking on Windows [`.github/workflows/ci-labels-windows.yml:83-89`]().
- `windows-shell`: Executes native shell compatibility tests [`.github/workflows/ci-labels-windows.yml:121-125`]().
- `windows-test`: Runs the full pytest suite on Windows if `full_suite` is `true` [`.github/workflows/ci-labels-windows.yml:170-176`]().

The `infrastructure.process.windows_job` module and related tests (`tests/infrastructure/process/test_windows_job.py`) are critical for ensuring correct process management on Windows, including handling environment blocks and process cleanup [tests/infrastructure/process/test_windows_job.py:27-34], [tests/infrastructure/process/test_windows_job.py:88-169]().

Sources:
- [.github/workflows/ci-labels-windows.yml:1-2]()
- [.github/workflows/ci-labels-windows.yml:7-9]()
- [.github/workflows/ci-labels-windows.yml:32-53]()
- [.github/workflows/ci-labels-windows.yml:56-57]()
- [.github/workflows/ci-labels-windows.yml:83-89]()
- [.github/workflows/ci-labels-windows.yml:91-92]()
- [.github/workflows/ci-labels-windows.yml:121-125]()
- [.github/workflows/ci-labels-windows.yml:128-129]()
- [.github/workflows/ci-labels-windows.yml:170-176]()
- [infrastructure/process/windows_job.py]()
- [tests/infrastructure/process/test_windows_job.py:27-34]()
- [tests/infrastructure/process/test_windows_job.py:88-169]()

## Release and Release-Safety Workflows

The project includes dedicated workflows for managing releases and ensuring their safety.

### `release.yml`

This workflow (not detailed in the provided snippets but mentioned in `README.md`) is responsible for building and publishing release artifacts [`.github/workflows/README.md:16`](). It typically involves steps like compiling code, packaging, and deploying to distribution channels.

### `release-safety-scheduled.yml`

This workflow runs hourly to perform regression checks on the latest release [`.github/workflows/README.md:15`](). Its purpose is to catch any issues that might have been introduced post-release or that manifest over time in a production-like environment.

Sources:
- [.github/workflows/README.md:15]()
- [.github/workflows/README.md:16]()

## CodeQL

CodeQL is used for static analysis to find security vulnerabilities and quality issues. The `codeql.yml` workflow manages these scans [`.github/workflows/codeql.yml:1`]().

### Full Scans

Full CodeQL scans for Python and JavaScript/TypeScript are performed on `main` branch pushes and weekly schedules [`.github/workflows/codeql.yml:4-6`, `.github/workflows/codeql.yml:43`](). These scans use the `security-and-quality` query suite defined in `.github/codeql/codeql-config.yml` [`.github/workflows/codeql.yml:53-54`, tests/github_ci/test_pr_pipeline_slo.py:37](). The `category` is set to `/language:${{ matrix.language }}` to ensure that each full scan supersedes previous results, preventing stale alerts [`.github/workflows/codeql.yml:61-62`]().

### PR Benchmarks

A `pr-fast` profile is available for manual triggering via `workflow_dispatch` [`.github/workflows/codeql.yml:9-18`](). This profile uses a more focused set of queries defined in `.github/codeql/codeql-pr-config.yml` and targets only Python, making it faster for PR-specific benchmarks [`.github/workflows/codeql.yml:79-80`, tests/github_ci/test_pr_pipeline_slo.py:47](). It's designed to be run on demand to quickly assess the security impact of a pull request without running the full, time-consuming scan.

#### Diagram: CodeQL Workflow

```mermaid
graph TD
    A[Push to main] --> B{codeql.yml};
    C[Weekly Schedule] --> B;
    D[Manual Trigger (workflow_dispatch)] --> B;

    B -- if profile == "full" or push/schedule --> E[Analyze full (Python, JS/TS)];
    E -- Uses --> F[.github/codeql/codeql-config.yml];
    F -- Queries --> G[security-and-quality];
    E -- Outputs --> H[Full CodeQL Security Events];

    B -- if profile == "pr-fast" and manual --> I[Analyze PR benchmark (Python)];
    I -- Uses --> J[.github/codeql/codeql-pr-config.yml];
    J -- Queries --> K[Default Python Queries];
    I -- Outputs --> L[PR CodeQL Security Events];
```

Sources:
- [.github/codeql/codeql-config.yml]()
- [.github/codeql/codeql-pr-config.yml]()
- [.github/workflows/codeql.yml:1]()
- [.github/workflows/codeql.yml:4-6]()
- [.github/workflows/codeql.yml:9-18]()
- [.github/workflows/codeql.yml:43]()
- [.github/workflows/codeql.yml:53-54]()
- [.github/workflows/codeql.yml:61-62]()
- [.github/workflows/codeql.yml:79-80]()
- [tests/github_ci/test_pr_pipeline_slo.py:37]()
- [tests/github_ci/test_pr_pipeline_slo.py:47]()

## Installer Canary

The `installer-canary.yml` workflow performs post-publish canary deployments for the public install paths [`.github/workflows/README.md:17`](). This includes testing installations from the CDN, GitHub release resolution, and platform-specific installers on Linux, macOS, and Windows. This ensures that the installation process remains robust and functional after new releases.

Sources:
- [.github/workflows/README.md:17]()

## Telemetry Integrity

The `telemetry-integrity.yml` workflow runs post-merge to verify the integrity of telemetry data [`.github/workflows/README.md:18`](). It performs identity and login probes in fresh processes across Linux, macOS, Windows, and a Linux container environment. This helps ensure that user identity and login information are correctly captured and transmitted by the telemetry system. Detailed integrity checks are documented in `tests/analytics/INTEGRITY.md`.

Sources:
- [.github/workflows/README.md:18]()

## PR Automation Scripts and Templates

Several GitHub Actions workflows and templates automate aspects of the pull request lifecycle.

### `greptile-pr-reminder.yml`

This workflow posts a reminder about Greptile code review on new or reopened pull requests [`.github/workflows/greptile-pr-reminder.yml:1-3`](). It uses `pull_request_target` to allow commenting on PRs from forks and provides instructions on how to trigger a Greptile review and achieve a 5/5 confidence score [`.github/workflows/greptile-pr-reminder.yml:32-45`]().

### `celebrate-merged-pr.yml`

After a pull request is merged, this workflow posts a celebratory comment on the PR thread [`.github/workflows/README.md:13`](). The comment includes a random congratulatory message and a GIF, along with a link to the project's Discord server [`.github/scripts/merged_pr_celebration_message.py:115-120`](). The messages are defined in `merged_pr_celebration_message.py` [`.github/scripts/merged_pr_celebration_message.py:11-98`]().

### `good-first-issue-assign.yml`

This workflow automatically assigns "good first issue" labels to new contributors [`.github/workflows/README.md:14`](). The `good_first_issue_assign.py` script determines eligibility based on whether the commenter has no merged or open PRs in the repository and is not an existing insider (OWNER, MEMBER, COLLABORATOR) [`.github/scripts/good_first_issue_assign.py:30-31`, `.github/scripts/good_first_issue_assign.py:81-104`](). It also ensures only one assignment per eligible contributor and one auto-assignment per issue [`.github/scripts/good_first_issue_assign.py:10-11`]().

### `PULL_REQUEST_TEMPLATE.md`

This template provides a structured format for pull request descriptions, guiding contributors to include essential information such as changes made, demo/screenshots, AI usage disclosure, implementation approach, and a self-review checklist [`.github/PULL_REQUEST_TEMPLATE.md:1-46`](). The AI usage section is particularly notable, requiring contributors to confirm review, understanding, testing, and adherence to coding standards for any AI-generated code [`.github/PULL_REQUEST_TEMPLATE.md:13-22`]().

Sources:
- [.github/PULL_REQUEST_TEMPLATE.md:1-46]()
- [.github/scripts/good_first_issue_assign.py:10-11]()
- [.github/scripts/good_first_issue_assign.py:30-31]()
- [.github/scripts/good_first_issue_assign.py:81-104]()
- [.github/scripts/merged_pr_celebration_message.py:11-98]()
- [.github/scripts/merged_pr_celebration_message.py:115-120]()
- [.github/workflows/README.md:13]()
- [.github/workflows/README.md:14]()
- [.github/workflows/greptile-pr-reminder.yml:1-3]()
- [.github/workflows/greptile-pr-reminder.yml:32-45]()

## Pre-commit Configuration

The `.pre-commit-config.yaml` file defines hooks that run automatically before commits are made. This helps maintain code quality and consistency.

Current hooks include:
- **Gitleaks**: Scans for sensitive information (e.g., API keys, passwords) to prevent accidental exposure [`.pre-commit-config.yaml:1-6`]().
- **Ruff**:
    - `ruff-check`: Performs linting checks without automatically fixing issues [`.pre-commit-config.yaml:9-12`]().
    - `ruff-format`: Checks code formatting against defined standards [`.pre-commit-config.yaml:13-16`]().

These hooks are configured to run on specific directories (`config`, `core`, `gateway`, `integrations`, `platform`, `surfaces`, `tools`, `tests`) to ensure comprehensive coverage of the codebase [`.pre-commit-config.yaml:11`, `.pre-commit-config.yaml:15`]().

Sources:
- [.pre-commit-config.yaml:1-6]()
- [.pre-commit-config.yaml:9-12]()
- [.pre-commit-config.yaml:11]()
- [.pre-commit-config.yaml:13-15]()
- [.pre-commit-config.yaml:15]()

---

# Page: Documentation Site & Daily Updates

# Documentation Site & Daily Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [docs/custom.css](docs/custom.css)
- [docs/daily-updates/2026-04-28.mdx](docs/daily-updates/2026-04-28.mdx)
- [docs/daily-updates/2026-04-29.mdx](docs/daily-updates/2026-04-29.mdx)
- [docs/daily-updates/2026-04-30.mdx](docs/daily-updates/2026-04-30.mdx)
- [docs/daily-updates/2026-05-01.mdx](docs/daily-updates/2026-05-01.mdx)
- [docs/daily-updates/2026-05-02.mdx](docs/daily-updates/2026-05-02.mdx)
- [docs/daily-updates/2026-05-03.mdx](docs/daily-updates/2026-05-03.mdx)
- [docs/daily-updates/2026-05-04.mdx](docs/daily-updates/2026-05-04.mdx)
- [docs/daily-updates/2026-05-05.mdx](docs/daily-updates/2026-05-05.mdx)
- [docs/daily-updates/overview.mdx](docs/daily-updates/overview.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/index.mdx](docs/index.mdx)
- [docs/sidebar.css](docs/sidebar.css)
- [tests/tools/test_telemetry.py](tests/tools/test_telemetry.py)
- [tools/registry_discovery.py](tools/registry_discovery.py)

</details>



This section describes the OpenSRE documentation ecosystem, which consists of a Mintlify-powered public documentation site and an automated pipeline that generates daily engineering changelogs directly from GitHub activity. The documentation serves as the primary resource for onboarding, integration guides, and tracking the project's rapid development pace.

## Documentation Site Structure

The OpenSRE documentation is built using **Mintlify**, which consumes MDX files and a central configuration file to generate a structured, searchable site. The navigation hierarchy and site-wide settings are managed in `docs/docs.json` [docs/docs.json:1-209]().

### Key Components
*   **Navigation Hierarchy**: Defined in the `navigation` block of `docs/docs.json`, organizing content into logical tabs such as "Welcome", "Get started", "CI/CD", "Using the shell", "Run it anywhere", "Platform", and "Integrations" [docs/docs.json:29-209]().
*   **Styling**: Custom CSS files like `sidebar.css` [docs/sidebar.css:1-167]() and `custom.css` [docs/custom.css:1-246]() are used to override Mintlify's default styles, ensuring consistent branding and typography across the site [docs/docs.json:15-19]().
*   **Integration Guides**: Pages are categorized under "Integrations" for various services, including "Monitoring", "Incidents", "Cloud", "Code and CI", "Collaboration", and "Messaging" [docs/docs.json:106-209]().
*   **Assets and Snippets**: The documentation includes assets like images (e.g., `/images/onboarding-ci-analysis-report.png` [docs/index.mdx:49-49]()) and code snippets to illustrate usage (e.g., `curl -fsSL https://install.opensre.com | bash -s -- -dc` [docs/index.mdx:42-42]()).

For details, see [Documentation Site Structure](#11.1).

### Documentation Configuration Overview
The following diagram illustrates how the `docs.json` file structures the documentation site, linking to various content and styling assets.

**Diagram: Documentation Site Configuration**
```mermaid
graph TD
    A[("docs/docs.json")] --> B{"Theme: mint"}
    A --> C{"Name: OpenSRE Documentation"}
    A --> D{"Styles"}
    D --> D1["/sidebar.css"]
    D --> D2["/custom.css"]
    A --> E{"Scripts"}
    E --> E1["/toc-actions.js"]
    E --> E2["https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"]
    E --> E3["/radar-chart.js"]
    A --> F{"Navigation Groups"}
    F --> F1["Welcome"]
    F --> F2["Get started"]
    F --> F3["CI/CD"]
    F --> F4["Using the shell"]
    F --> F5["Run it anywhere"]
    F --> F6["Platform"]
    F --> F7["Integrations"]
    F7 --> F7a["Monitoring"]
    F7 --> F7b["Incidents"]
    F7 --> F7c["Cloud"]
    F7 --> F7d["Code and CI"]
    F7 --> F7e["Collaboration"]
    F7 --> F7f["Messaging"]
```
Sources: [docs/docs.json:1-209](), [docs/custom.css:1-246](), [docs/sidebar.css:1-167]()

---

## Daily Update Generation Pipeline

OpenSRE maintains a high-velocity engineering log through an automated pipeline that scans merged pull requests and generates MDX-formatted daily updates. This ensures the community and maintainers have a clear view of shipped features and bug fixes without manual intervention.

### Pipeline Execution
The pipeline is orchestrated by a GitHub Action (typically `daily-update.yml`). It runs on a cron schedule, targeting the previous calendar day in London time (`Europe/London`) [docs/daily-updates/overview.mdx:6-6](). The `Generator version` and `UTC window` are included in the metadata of each generated update [docs/daily-updates/2026-05-05.mdx:44-46]().

### Core Logic
The generation process transforms raw GitHub PR data into structured engineering highlights:
1.  **PR Scanning**: The pipeline identifies PRs merged within the last 24 hours, such as `feat(integrations): support Cursor Agent CLI as non-interactive LLM backend` [docs/daily-updates/2026-05-05.mdx:12-12]().
2.  **Highlight Extraction**: Key changes are summarized, including the author and contributors, and categorized by type (e.g., `feat`, `fix`, `chore`, `test`, `docs`) [docs/daily-updates/2026-05-05.mdx:10-31]().
3.  **Source Pull Requests**: Each highlight is linked back to its original GitHub pull request, providing direct access to the code changes and discussion (e.g., `[#1291](https://github.com/Tracer-Cloud/opensre/pull/1291)`) [docs/daily-updates/2026-05-05.mdx:35-49]().

### Output Format
Updates are saved to `docs/daily-updates/` as MDX files. Each file contains:
*   **Highlights**: A summary of significant features, fixes, and chores [docs/daily-updates/2026-05-05.mdx:10-31]().
*   **Archive Index**: A central `overview.mdx` file serves as the navigation hub for historical updates, providing links to specific dates [docs/daily-updates/overview.mdx:19-50]().

For details, see [Daily Update Generation Pipeline](#11.2).

### Daily Update Data Flow
The following diagram illustrates how raw GitHub activity is transformed into structured documentation.

**Diagram: PR Activity to MDX Generation**
```mermaid
graph TD
    subgraph "GitHub"
        PRs[("Pull Requests Merged")]
        GH_API["GitHub REST API"]
    end

    subgraph "Automated Pipeline"
        PR_Scanner["Scan Merged PRs"]
        Highlight_Extractor["Extract Highlights & Metadata"]
        MDX_Formatter["Format as MDX"]
    end

    subgraph "Documentation Site"
        Daily_MDX["docs/daily-updates/YYYY-MM-DD.mdx"]
        Overview_Index["docs/daily-updates/overview.mdx"]
    end

    PRs --> GH_API
    GH_API --> PR_Scanner
    PR_Scanner --> Highlight_Extractor
    Highlight_Extractor --> MDX_Formatter
    MDX_Formatter --> Daily_MDX
    Daily_MDX --> Overview_Index
```
Sources: [docs/daily-updates/overview.mdx:1-51](), [docs/daily-updates/2026-05-05.mdx:1-49](), [docs/daily-updates/2026-05-04.mdx:1-45](), [docs/daily-updates/2026-05-03.mdx:1-48](), [docs/daily-updates/2026-05-02.mdx:1-44]()

---

# Page: Documentation Site Structure

# Documentation Site Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [config/constants/opensearch.py](config/constants/opensearch.py)
- [docs/custom.css](docs/custom.css)
- [docs/daily-updates/2026-04-28.mdx](docs/daily-updates/2026-04-28.mdx)
- [docs/daily-updates/2026-04-29.mdx](docs/daily-updates/2026-04-29.mdx)
- [docs/daily-updates/2026-04-30.mdx](docs/daily-updates/2026-04-30.mdx)
- [docs/daily-updates/2026-05-01.mdx](docs/daily-updates/2026-05-01.mdx)
- [docs/daily-updates/2026-05-02.mdx](docs/daily-updates/2026-05-02.mdx)
- [docs/daily-updates/2026-05-03.mdx](docs/daily-updates/2026-05-03.mdx)
- [docs/daily-updates/2026-05-04.mdx](docs/daily-updates/2026-05-04.mdx)
- [docs/daily-updates/2026-05-05.mdx](docs/daily-updates/2026-05-05.mdx)
- [docs/daily-updates/overview.mdx](docs/daily-updates/overview.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/index.mdx](docs/index.mdx)
- [docs/integrations/databases/opensearch.mdx](docs/integrations/databases/opensearch.mdx)
- [docs/sidebar.css](docs/sidebar.css)
- [integrations/elasticsearch/client.py](integrations/elasticsearch/client.py)
- [integrations/elasticsearch/search_failures.py](integrations/elasticsearch/search_failures.py)
- [integrations/elasticsearch/tools/__init__.py](integrations/elasticsearch/tools/__init__.py)
- [integrations/opensearch/tools/opensearch_analytics_tool/__init__.py](integrations/opensearch/tools/opensearch_analytics_tool/__init__.py)
- [tests/integrations/elasticsearch/test_client.py](tests/integrations/elasticsearch/test_client.py)
- [tests/tools/test_elasticsearch_logs_tool.py](tests/tools/test_elasticsearch_logs_tool.py)
- [tests/tools/test_opensearch_analytics_tool.py](tests/tools/test_opensearch_analytics_tool.py)
- [tests/tools/test_telemetry.py](tests/tools/test_telemetry.py)
- [tools/registry_discovery.py](tools/registry_discovery.py)

</details>



The OpenSRE documentation site is a technical resource built using the **Mintlify** framework. It serves as the primary interface for users to understand system architecture, integration procedures, and automated engineering updates. The site is structured to support both high-level conceptual overviews and deep-dive technical references for the 90+ tools and 40+ integrations supported by the platform.

## Mintlify Configuration

The core of the documentation site is governed by `docs/docs.json`, which defines the navigation hierarchy, visual theme, and external script integrations.

### Navigation Hierarchy
The site is organized into several high-level tabs and groups:
*   **Welcome:** Contains introductory pages like `index`, `showcase`, `features`, and `faq` [docs/docs.json:31-39]().
*   **Get started:** Covers installation guides including `quickstart`, `install/index`, `install/install-local`, `install/install-enterprise`, and platform-specific instructions for `macos`, `linux-local`, `windows-local`, and `docker` [docs/docs.json:41-60](). It also includes `environment-variables` and `remote-sync` [docs/docs.json:58-59]().
*   **CI/CD:** Dedicated section for CI/CD related topics such as `overview`, `cicd-analytics-demo`, `github-ci-fix`, `ci-repair-agent`, and `github-ci-health-scan` [docs/docs.json:62-69]().
*   **Using the shell:** Guides for interactive shell usage, including `interactive-shell-commands`, `interactive-shell-assistant`, and `goals` [docs/docs.json:71-78]().
*   **Run it anywhere:** Advanced deployment and usage patterns like `deployment`, `headless-cli`, `api`, `python-api`, and `hosting-the-agent` [docs/docs.json:80-88]().
*   **Platform:** Covers core platform concepts such as `llm-providers`, `multi-instance-integrations`, `masking`, `interactive-shell-privacy`, `sessions`, `principal-scoped-storage`, `memory`, `work-management`, `fleet`, `cron`, and `closed-loop-learning` [docs/docs.json:90-104]().
*   **Integrations:** A comprehensive section for various integrations, categorized into:
    *   **Monitoring:** Includes `azure-monitor`, `betterstack`, `coralogix`, `datadog`, `grafana`, `grafana_annotations`, `groundcover`, `honeycomb`, `new_relic`, `openobserve`, `posthog`, `posthog-mcp`, `signoz`, `splunk`, `tempo`, `victoria_logs`, and `x-mcp` [docs/docs.json:111-131]().
    *   **Incidents:** Covers `alertmanager`, `runbook-guided-investigations`, `incident_io`, `opsgenie`, `pagerduty`, `sentry`, `sentry-mcp`, `servicenow`, and `fix-sentry-issue` [docs/docs.json:133-146]().
    *   **Cloud:** Includes `argocd`, `aws`, `aws_lambda`, `cloudtrail_events`, `ec2`, `elb`, `helm`, `kubernetes`, `yandex-cloud`, `railway`, `s3`, `sqs_queues`, and `vercel` [docs/docs.json:148-165]().
    *   **Code and CI:** Features `architecture-audit-tool`, `structured-file-tool`, `counting-files`, `bitbucket`, `github`, `github-security-fix`, `resolve-merge-conflicts`, `github-workflow-tools`, `github-actions`, `gitlab`, `jenkins`, and `pi-coding` [docs/docs.json:167-183]().
    *   **Collaboration:** Covers `google-docs`, `jira`, and `trello` [docs/docs.json:185-192]().
    *   **Messaging:** Includes `index`, `smtp`, `buzz`, `slack`, `discord`, `telegram`, `rocketchat`, `whatsapp`, and `twilio-sms` [docs/docs.json:194-208]().

### Visuals and Theming
The site uses the `mint` theme with a primary color of `#000000` and a dark mode preference [docs/docs.json:3-13](). Custom typography, specifically "Britti Sans Trial", is enforced via `docs/custom.css` for headings and body prose [docs/custom.css:3-25, docs/custom.css:113-169]().

### External Integrations
The site integrates several scripts and styles for enhanced functionality:
*   **Chart.js & radar-chart.js:** Used for visualizing performance benchmarks and tool capabilities [docs/docs.json:20-21]().
*   **toc-actions.js:** Injected script for custom Table of Contents behavior [docs/docs.json:19, docs/custom.css:88-105]().
*   **sidebar.css:** Provides specific layout overrides for the navigation pane [docs/docs.json:16]().

Sources: [docs/docs.json:1-208](), [docs/custom.css:1-246]()

## Integration & Messaging Docs

Documentation for integrations follows a standardized MDX format. These pages serve as the source of truth for configuration and the `opensre integrations verify` CLI command.

### Integration Page Structure
Integration pages (e.g., `docs/integrations/monitoring/splunk.mdx`, `docs/integrations/cloud/helm.mdx`, `docs/integrations/incidents/sentry.mdx`) typically include:
1.  **Onboarding:** Guidance on using `opensre onboard` or `opensre integrations setup <service>` to configure credentials. For example, the OpenSearch documentation explicitly mentions `OPENSEARCH_INTEGRATION_SETUP_CLI` and `OPENSEARCH_INTEGRATION_SETUP_SLASH` for setup [config/constants/opensearch.py:1-2]().
2.  **Verification:** Instructions for running `opensre integrations verify <name>` to check connectivity.
3.  **Environment Variables:** Reference for manual configuration via `.env` files. The `.env.example` file provides a comprehensive list of environment variables for various LLM providers and integrations [.env.example:1-193]().
4.  **Investigation Tools:** A table of specific tools the agent can use (e.g., `query_opensearch_analytics` for OpenSearch [integrations/opensearch/tools/opensearch_analytics_tool/__init__.py:72-73](), `query_elasticsearch_logs` for Elasticsearch [integrations/elasticsearch/tools/__init__.py:48-49]()).

### Messaging Transports
OpenSRE supports multiple messaging platforms for delivery and two-way chat.
*   **Slack:** Supports both **Incoming Webhooks** for delivery and **Socket Mode** for interactive chat.
*   **Telegram:** Uses `TELEGRAM_BOT_TOKEN` and `TELEGRAM_DEFAULT_CHAT_ID`. It supports two-way chat via numeric user ID allow-listing.
*   **Twilio & WhatsApp:** Delivery-only transports via the Twilio API.

**Messaging Credential Resolution**
The `integrations/telegram/tools/telegram_send_message_tool.py` module demonstrates how tools resolve credentials internally using `load_credentials_from_env` to avoid leaking secrets in traces.

```mermaid
graph TD
    subgraph "integrations/telegram/tools/telegram_send_message_tool.py"
        T_RUN["telegram_send_message.run()"]
        LC["load_credentials_from_env()"]
        SR["send_telegram_report()"]
    end

    subgraph "Credential_Space"
        STORE["~/.opensre/integrations.json"]
        ENV["os.environ['TELEGRAM_BOT_TOKEN']"]
        KEYRING["system_keyring"]
    end

    T_RUN -- "Calls" --> LC
    LC -- "Priority_1" --> STORE
    LC -- "Priority_2" --> ENV
    LC -- "Priority_3" --> KEYRING
    T_RUN -- "Calls" --> SR
    SR -- "Dispatches_to" --> TELEGRAM_API["Telegram_Bot_API"]
```

Sources: [config/constants/opensearch.py:1-2](), [.env.example:1-193](), [integrations/opensearch/tools/opensearch_analytics_tool/__init__.py:72-73](), [integrations/elasticsearch/tools/__init__.py:48-49]()

## Automated Daily Updates

The `docs/daily-updates/` directory contains an automated changelog. This pipeline scans merged pull requests to create daily MDX summaries.

### Data Flow: PR to Documentation
The following diagram illustrates how code changes are transformed into documentation entities.

**Documentation Generation Flow**
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        PR["GitHub_Pull_Request"]
        LABELS["PR_Labels_and_Metadata"]
        FILES["Changed_Files_app_integrations_etc"]
    end

    subgraph "Automation_Space"
        GA["daily-update.yml_Action"]
        GEN["opensre_2026.4.x_Generator"]
    end

    subgraph "Documentation_Space"
        MDX["docs/daily-updates/YYYY-MM-DD.mdx"]
        IDX["docs/daily-updates/overview.mdx"]
    end

    PR --> GA
    GA --> GEN
    GEN -- "Scans" --> FILES
    GEN -- "Extracts" --> LABELS
    GEN -- "Generates" --> MDX
    MDX -- "Listed_in" --> IDX
```

### Daily Update Content
The `docs/daily-updates/overview.mdx` file acts as the index for these updates [docs/daily-updates/overview.mdx:1-17](). Each entry captures:
*   **Latest Updates:** Highlights of recent engineering work, such as adding VictoriaLogs or Cursor Agent support [docs/daily-updates/overview.mdx:12-17]().
*   **Archive:** Historical records of updates dating back through the project's history [docs/daily-updates/overview.mdx:21-50]().

Sources: [docs/daily-updates/overview.mdx:1-51]()

## Visualization and Assets

The documentation site uses custom JavaScript and assets to provide a high-fidelity technical experience.

### Radar Chart Visualization
The `docs/radar-chart.js` script (powered by Chart.js) renders performance metrics. Container and tooltip styling for these charts are defined in `docs/custom.css` [docs/custom.css:29-82]() and referenced in `docs/docs.json` [docs/docs.json:20-21]().

### Asset Mapping
The documentation relies on a specific set of styles and scripts to render interactive elements.

**Asset Mapping**
```mermaid
graph LR
    subgraph "Static_Assets"
        FAV["/favicon.ico"]
        LOGO["/images/how_tracer_works.png"]
        FONTS["/essentials/fonts/BrittiSansTrial-*"]
    end

    subgraph "Mintlify_Configuration"
        D_JSON["docs/docs.json"]
        C_CSS["docs/custom.css"]
        R_JS["docs/radar-chart.js"]
        T_JS["docs/toc-actions.js"]
    end

    FAV -- "favicon" --> D_JSON
    LOGO -- "hero_image" --> docs/index.mdx
    FONTS -- "loaded_by" --> C_CSS
    R_JS -- "scripts" --> D_JSON
    T_JS -- "scripts" --> D_JSON
    C_CSS -- "styles" --> D_JSON
```

Sources: [docs/docs.json:1-25](), [docs/custom.css:1-246](), [docs/index.mdx:99-104]()

---

# Page: Daily Update Generation Pipeline

# Daily Update Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [docs/custom.css](docs/custom.css)
- [docs/daily-updates/2026-04-28.mdx](docs/daily-updates/2026-04-28.mdx)
- [docs/daily-updates/2026-04-29.mdx](docs/daily-updates/2026-04-29.mdx)
- [docs/daily-updates/2026-04-30.mdx](docs/daily-updates/2026-04-30.mdx)
- [docs/daily-updates/2026-05-01.mdx](docs/daily-updates/2026-05-01.mdx)
- [docs/daily-updates/2026-05-02.mdx](docs/daily-updates/2026-05-02.mdx)
- [docs/daily-updates/2026-05-03.mdx](docs/daily-updates/2026-05-03.mdx)
- [docs/daily-updates/2026-05-04.mdx](docs/daily-updates/2026-05-04.mdx)
- [docs/daily-updates/2026-05-05.mdx](docs/daily-updates/2026-05-05.mdx)
- [docs/daily-updates/overview.mdx](docs/daily-updates/overview.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/index.mdx](docs/index.mdx)
- [docs/sidebar.css](docs/sidebar.css)
- [integrations/buzz/credentials.py](integrations/buzz/credentials.py)
- [integrations/daily_update.py](integrations/daily_update.py)
- [integrations/prefect/client.py](integrations/prefect/client.py)
- [integrations/rocketchat/alarms.py](integrations/rocketchat/alarms.py)
- [integrations/rocketchat/credentials.py](integrations/rocketchat/credentials.py)
- [integrations/telegram/alarms.py](integrations/telegram/alarms.py)
- [integrations/telegram/credentials.py](integrations/telegram/credentials.py)
- [tests/integrations/test_rocketchat_alarms.py](tests/integrations/test_rocketchat_alarms.py)
- [tests/scheduler/test_credentials.py](tests/scheduler/test_credentials.py)
- [tests/tools/test_telemetry.py](tests/tools/test_telemetry.py)
- [tools/registry_discovery.py](tools/registry_discovery.py)

</details>



The Daily Update Generation Pipeline is an automated engineering changelog system that scans GitHub pull requests, summarizes technical changes using LLMs, and publishes MDX-based documentation updates. It ensures that the OpenSRE project maintains a transparent, daily-cadence record of features, fixes, and contributor acknowledgments.

## Pipeline Overview

The pipeline operates on a scheduled basis, targeting the "yesterday" window in the Europe/London timezone to ensure all end-of-day merges are captured. It produces three primary outputs:
1. A new MDX file in `docs/daily-updates/YYYY-MM-DD.mdx` [docs/daily-updates/overview.mdx:12-17]().
2. An updated index in the documentation navigation structure [docs/docs.json:233-243]().
3. A rendered summary of engineering impact including human contributor acknowledgments [docs/daily-updates/overview.mdx:6-17]().

### Data Flow and Architecture

The following diagram illustrates the flow from GitHub events to published documentation.

**Daily Update System Flow**
```mermaid
graph TD
    subgraph "GitHub_Actions_Space"
        A["daily-update.yml (Schedule)"] --> B["merged_pr_celebration_message.py"]
    end

    subgraph "Logic_Space_(Code_Entities)"
        B --> C["Contributor Selection"]
        C --> D["GIF & Template Randomizer"]
        D --> E["MDX Generator"]
    end

    subgraph "Storage_&_Presentation"
        E --> H["docs/daily-updates/*.mdx"]
        E --> I["docs/docs.json"]
        H --> J["Mintlify Docs Site"]
    end
```
Sources: `[.github/scripts/merged_pr_celebration_message.py:1-124]()`, `[docs/docs.json:1-22]()`, `[docs/daily-updates/overview.mdx:1-17]()`

## Core Implementation

The pipeline logic is supported by scripts that manage PR celebrations and documentation updates. It uses the GitHub REST API to fetch pull requests merged within a specific 24-hour window.

### PR Celebration and Acknowledgments

The `merged_pr_celebration_message.py` script is responsible for generating the human-centric part of the update. It acknowledges contributors with randomized, high-energy templates and GIFs [ .github/scripts/merged_pr_celebration_message.py:11-113]().

| Component | Role |
| :--- | :--- |
| `templates` | A list of strings for congratulating contributors (e.g., "The diff gods are pleased") [.github/scripts/merged_pr_celebration_message.py:11-98](). |
| `gif_blocks` | A collection of repository-hosted GIF URLs for visual flair [.github/scripts/merged_pr_celebration_message.py:102-113](). |
| `CONTRIBUTOR_LOGIN` | Environment variable identifying the PR author [.github/scripts/merged_pr_celebration_message.py:9-9](). |
| `comment.md` | The output file used by GitHub Actions to post the celebration comment [.github/scripts/merged_pr_celebration_message.py:123-124](). |

Sources: `[.github/scripts/merged_pr_celebration_message.py:1-124]()`

### GitHub Integration and Filtering

The pipeline ensures quality through specific patterns:
- **Bot Filtering**: Automated PRs are excluded to focus on human engineering impact.
- **Timezone Alignment**: The generation window is fixed to Europe/London [docs/daily-updates/overview.mdx:6-6]().
- **PR Context**: The system links directly to PR numbers (e.g., #1182, #126) to provide a clear audit trail [docs/daily-updates/overview.mdx:13-14]().

## Documentation Integration

The generated updates are integrated into the Mintlify documentation site via `docs/docs.json`.

### MDX Format
Each daily update follows a standard MDX structure as seen in the daily update archive:
- **Frontmatter**: Includes title and description with the specific date [docs/daily-updates/overview.mdx:1-4]().
- **Latest Updates Table**: A summary table showing the date and a brief highlight of the changes [docs/daily-updates/overview.mdx:10-17]().
- **Archive**: A historical list of all generated updates [docs/daily-updates/overview.mdx:19-50]().

**Natural Language to Code Mapping**
```mermaid
graph LR
    subgraph "Natural_Language_Inputs"
        PR_Data["PR Titles & Authors"]
    end

    subgraph "Code_Entity_Space"
        Script["merged_pr_celebration_message.py"]
        MDX["docs/daily-updates/*.mdx"]
        Nav["docs/docs.json"]
    end

    PR_Data --> Script
    Script --> MDX
    MDX --> Nav
```
Sources: `[.github/scripts/merged_pr_celebration_message.py:1-5]()`, `[docs/daily-updates/overview.mdx:12-17]()`, `[docs/docs.json:233-243]()`

### Navigation and Indexing
The pipeline updates the `docs/docs.json` navigation hierarchy to ensure the new pages are discoverable. The "Messaging" and "Integrations" sections are often the primary beneficiaries of these daily updates [docs/docs.json:120-243]().

Sources: `[docs/docs.json:1-253]()`, `[docs/daily-updates/overview.mdx:1-51]()`

---

# Page: Glossary

# Glossary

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
- [core/agent_harness/prompts/action/text.py](core/agent_harness/prompts/action/text.py)
- [core/agent_harness/prompts/opensre_system_prompt.md](core/agent_harness/prompts/opensre_system_prompt.md)
- [core/agent_harness/spi/prompt_chrome.py](core/agent_harness/spi/prompt_chrome.py)
- [core/agent_harness/turns/action_driver.py](core/agent_harness/turns/action_driver.py)
- [core/agent_harness/turns/display_text.py](core/agent_harness/turns/display_text.py)
- [core/agent_harness/turns/orchestrator.py](core/agent_harness/turns/orchestrator.py)
- [docs/good-first-issues/README.md](docs/good-first-issues/README.md)
- [gateway/tests/test_harness_behaviour_border.py](gateway/tests/test_harness_behaviour_border.py)
- [infrastructure/deployment/packaging/sync_release_version.py](infrastructure/deployment/packaging/sync_release_version.py)
- [infrastructure/scheduling/scheduler/loop_constants.py](infrastructure/scheduling/scheduler/loop_constants.py)
- [infrastructure/scheduling/scheduler/loop_prompt.py](infrastructure/scheduling/scheduler/loop_prompt.py)
- [infrastructure/scheduling/scheduler/loops.py](infrastructure/scheduling/scheduler/loops.py)
- [infrastructure/scheduling/scheduler/runner.py](infrastructure/scheduling/scheduler/runner.py)
- [infrastructure/scheduling/scheduler/storage/__init__.py](infrastructure/scheduling/scheduler/storage/__init__.py)
- [infrastructure/scheduling/scheduler/storage/run_store.py](infrastructure/scheduling/scheduler/storage/run_store.py)
- [infrastructure/scheduling/scheduler/storage/task_store.py](infrastructure/scheduling/scheduler/storage/task_store.py)
- [infrastructure/scheduling/scheduler/types.py](infrastructure/scheduling/scheduler/types.py)
- [integrations/_catalog_impl.py](integrations/_catalog_impl.py)
- [integrations/catalog.py](integrations/catalog.py)
- [integrations/cli.py](integrations/cli.py)
- [integrations/effective_models.py](integrations/effective_models.py)
- [integrations/registry.py](integrations/registry.py)
- [integrations/store.py](integrations/store.py)
- [mypy.ini](mypy.ini)
- [pyproject.toml](pyproject.toml)
- [pytest.ini](pytest.ini)
- [ruff.toml](ruff.toml)
- [surfaces/cli/commands/cron.py](surfaces/cli/commands/cron.py)
- [surfaces/interactive_shell/ui/action_rendering.py](surfaces/interactive_shell/ui/action_rendering.py)
- [surfaces/shared/doctor_checks.py](surfaces/shared/doctor_checks.py)
- [tests/cli/test_cron_command.py](tests/cli/test_cron_command.py)
- [tests/cli/test_integrations.py](tests/cli/test_integrations.py)
- [tests/cli/test_integrations_setup_github.py](tests/cli/test_integrations_setup_github.py)
- [tests/core/agent/orchestration/test_action_prompt.py](tests/core/agent/orchestration/test_action_prompt.py)
- [tests/core/agent/orchestration/test_quiet_shell_display.py](tests/core/agent/orchestration/test_quiet_shell_display.py)
- [tests/core/agent/prompts/test_goal_contract.py](tests/core/agent/prompts/test_goal_contract.py)
- [tests/core/agent/prompts/test_system_prompt_markdown.py](tests/core/agent/prompts/test_system_prompt_markdown.py)
- [tests/core/agent_harness/test_action_turn_outcome.py](tests/core/agent_harness/test_action_turn_outcome.py)
- [tests/core/agent_harness/turns/test_generic_tool_payload.py](tests/core/agent_harness/turns/test_generic_tool_payload.py)
- [tests/core/agent_harness/turns/test_update_plan_display.py](tests/core/agent_harness/turns/test_update_plan_display.py)
- [tests/integrations/test_catalog_multi_instance.py](tests/integrations/test_catalog_multi_instance.py)
- [tests/integrations/test_cli_spec_setup.py](tests/integrations/test_cli_spec_setup.py)
- [tests/integrations/test_configured_integration_services.py](tests/integrations/test_configured_integration_services.py)
- [tests/integrations/test_registry.py](tests/integrations/test_registry.py)
- [tests/integrations/test_registry_invariants.py](tests/integrations/test_registry_invariants.py)
- [tests/integrations/test_setup_spec_env_round_trip.py](tests/integrations/test_setup_spec_env_round_trip.py)
- [tests/interactive_shell/test_harness_api_border.py](tests/interactive_shell/test_harness_api_border.py)
- [tests/interactive_shell/ui/test_action_rendering.py](tests/interactive_shell/ui/test_action_rendering.py)
- [tests/packaging/test_sync_release_version.py](tests/packaging/test_sync_release_version.py)
- [tests/quality/test_pytest_duplicate_module_collection.py](tests/quality/test_pytest_duplicate_module_collection.py)
- [tests/scheduler/test_cron_rate_limit.py](tests/scheduler/test_cron_rate_limit.py)
- [tests/scheduler/test_executor.py](tests/scheduler/test_executor.py)
- [tests/scheduler/test_run_store.py](tests/scheduler/test_run_store.py)
- [tests/scheduler/test_runner.py](tests/scheduler/test_runner.py)
- [tests/scheduler/test_task_store.py](tests/scheduler/test_task_store.py)
- [tests/scheduler/test_types.py](tests/scheduler/test_types.py)
- [tests/shared/test_surface_border.py](tests/shared/test_surface_border.py)
- [uv.lock](uv.lock)

</details>



This page provides definitions for the core concepts, abbreviations, and domain-specific terms used throughout the OpenSRE codebase. It serves as a technical reference for engineers to map high-level SRE terminology to specific implementation details in the code.

## Core Concepts

### Agent Harness
The core runtime environment that orchestrates agent behavior, including prompt assembly, tool execution, session management, and LLM interaction. It's the central component for running agent turns.
*   **Implementation**: The `core/agent_harness` package contains the primary logic. Key components include `action_driver.py` for turn execution and `orchestrator.py` for overall flow.
*   **Key Files**: `core/agent_harness/turns/action_driver.py` [], `core/agent_harness/turns/orchestrator.py` []
Sources: `core/agent_harness/turns/action_driver.py`

### ReAct Turn
A single iteration within the agent's "Reason-Act" loop. During a ReAct turn, the agent receives a prompt, reasons about the next action, selects and executes a tool, and observes the tool's output. This process repeats until a goal is achieved or a stopping condition is met.
*   **Implementation**: The `run_react_agent_with_telemetry` function in `infrastructure.analytics.react_turn` is central to executing a ReAct turn. The `ActionTurnPlan` dataclass encapsulates the plan for a single action turn.
*   **Key Files**: `core/agent_harness/turns/action_driver.py:143-163` [], `infrastructure/analytics/react_turn.py` []
Sources: `core/agent_harness/turns/action_driver.py`

### ActionTurnPlan
A dataclass that encapsulates the complete plan and context for executing a single action-oriented turn. It includes the agent instance, user message, LLM client, iteration limits, deferred replies, prompt context, historical messages, and prompt size metrics.
*   **Implementation**: Defined as `ActionTurnPlan` in `core/agent_harness/turns/action_driver.py`.
*   **Key File**: `core/agent_harness/turns/action_driver.py:143-163` []
Sources: `core/agent_harness/turns/action_driver.py`

### TurnSnapshot
A point-in-time capture of an agent's state during a single ReAct loop iteration, used for persistence, UI rendering, and WAL recovery. It includes the prompt, tool calls, observations, and agent thoughts.
*   **Implementation**: Defined in `core/agent_harness/turns/turn_snapshot.py`.
*   **Key File**: `core/agent_harness/turns/turn_snapshot.py` []
Sources: `core/agent_harness/turns/action_driver.py`

### PromptEnvelope
The structured container for assembling the full prompt sent to the LLM. It organizes prompt components into different "tiers" (e.g., `STABLE`, `CONTEXT`, `VOLATILE`, `EPHEMERAL`) based on their volatility and caching characteristics. This helps optimize LLM interactions, especially with providers that support caching markers (like Anthropic).
*   **Implementation**: The `build_action_system_prompt_envelope` function in `core/agent_harness/prompts` constructs this envelope.
*   **Key Files**: `core/agent_harness/prompts/action/text.py` [], `core/agent_harness/prompts/kernel/envelope.py` []
Sources: `core/agent_harness/turns/action_driver.py`

### Skill / SKILL.md
A natural-language card or document (`SKILL.md`) that guides the agent's reasoning and workflow for a specific task. Skills are human-owned and define high-level steps, prerequisites, and success criteria. They can include references to small supporting scripts but are not meant to be deterministic pipelines.
*   **Implementation**: `SKILL.md` files are located in `core/agent_harness/prompts/skills/`, `integrations/`, and `tools/` directories. The `prepare_active_skill` function handles skill activation.
*   **Key Files**: `AGENTS.md:3-32` [], `pyproject.toml:164-171` [], `core/agent_harness/turns/skill_activation.py` []
Sources: `AGENTS.md`, `pyproject.toml`, `core/agent_harness/turns/action_driver.py`

### Skill Prerequisite Gate
A mechanism within a skill that checks if certain conditions are met before the skill can proceed. These gates ensure that the agent has the necessary information, credentials, or environment setup to execute the skill effectively.
*   **Implementation**: Skill prerequisites are defined within the `SKILL.md` files and evaluated during skill activation.
*   **Key File**: `core/agent_harness/turns/skill_activation.py` []
Sources: `core/agent_harness/turns/action_driver.py`

### Task Plan and Plan Evidence
The `task plan` is a structured, multi-step outline of the agent's intended actions to achieve a goal. `Plan evidence` refers to the outputs and observations collected during the execution of plan steps, which are used to update the plan's status and progress.
*   **Implementation**: Functions like `plan_advanced_this_turn` and `record_deliverable_shown` in `core/agent_harness/task_plan/evidence.py` manage plan evidence. The `update_plan` tool is used by the agent to modify the plan.
*   **Key Files**: `core/agent_harness/task_plan/evidence.py` [], `core/agent_harness/task_plan/conclusion.py` []
Sources: `core/agent_harness/turns/action_driver.py`

### SessionGoal / run_until
A `SessionGoal` represents a long-term objective for the agent that may span multiple turns. The `run_until` method or concept defines the conditions under which the agent should continue executing turns to achieve this goal, or when it should stop.
*   **Implementation**: The `Goal` class in `core/agent/goals.py` defines the goal structure. The `build_goal_reviewer` function evaluates goal progress.
*   **Key Files**: `core/agent/goals.py` [], `core/agent_harness/turns/goal_review.py` []
Sources: `core/agent_harness/turns/action_driver.py`

### RegisteredTool
An abstraction representing a tool that has been discovered and made available to the agent. It includes metadata like name, description, input schema, and the underlying callable function.
*   **Implementation**: Tools are registered via `tools/registry.py` and discovered through `registry_discovery.py`. The `@tool` decorator is used to mark functions as tools.
*   **Key Files**: `tools/registry.py` [], `tools/registry_discovery.py` [], `core/tool_framework/tool_decorator.py` []
Sources: `CONTRIBUTING.md`

### Tool Surface
Defines the context or interface through which a tool is exposed and can be invoked. Examples include `chat` (for interactive conversation), `action` (for agent-driven tool calls), or `investigation`. A tool can be available on one or more surfaces.
*   **Implementation**: The `surfaces` parameter in the `@tool` decorator specifies where a tool is available.
*   **Key File**: `CONTRIBUTING.md:95-95` []
Sources: `CONTRIBUTING.md`

### Slash_invoke
A mechanism within the interactive shell (REPL) to execute specific commands or tools directly using a slash prefix (e.g., `/goal`, `/integrations`). These commands often provide direct control over the session or access to meta-functionality.
*   **Implementation**: Handled by the `SLASH_COMMANDS` registry in `surfaces/interactive_shell/commands/registry.py`.
*   **Key File**: `surfaces/interactive_shell/commands/registry.py` []
Sources: `surfaces/interactive_shell/commands/registry.py`

### Exclusive Stdin
A state in the interactive shell where a specific command or process temporarily takes over standard input, preventing other shell interactions until it completes. This is common for interactive prompts or sub-processes.
*   **Implementation**: Managed within the `prompt_toolkit` UI components in `surfaces/interactive_shell/ui/`.
*   **Key File**: `surfaces/interactive_shell/ui/` []
Sources: `surfaces/interactive_shell/ui/`

### IntegrationSpec
A data structure that defines the configuration requirements and metadata for a specific external service integration (e.g., Grafana, Datadog). It includes details like environment variables, secrets, validation rules, and multi-instance support.
*   **Implementation**: Defined in `integrations/registry.py` and used by `integrations/_catalog_impl.py` for resolution.
*   **Key Files**: `integrations/registry.py` [], `integrations/_catalog_impl.py` []
Sources: `integrations/_catalog_impl.py`, `integrations/registry.py`

### StrictConfigModel
A Pydantic-based model used for defining and validating configuration for integrations. It enforces strict type checking and data validation, ensuring that integration configurations adhere to a defined schema.
*   **Implementation**: Used extensively across `integrations/` to define configuration classes.
*   **Key File**: `integrations/` (various `config.py` files within integration directories) []
Sources: `integrations/_catalog_impl.py`

### Multi-instance Config
A feature allowing the agent to manage and interact with multiple distinct instances of the same integration (e.g., multiple Grafana instances, each with its own URL and credentials).
*   **Implementation**: Supported by the integration registry and catalog, allowing configurations to be scoped by an instance name.
*   **Key Files**: `integrations/registry.py` [], `integrations/_catalog_impl.py` []
Sources: `integrations/_catalog_impl.py`, `integrations/registry.py`

### Hosted Gateway
A server-side component that provides a multi-transport agent service, allowing external clients (e.g., Slack, Telegram) to interact with OpenSRE agents. It manages session pools, turn execution, and messaging.
*   **Implementation**: The `gateway/` package contains the core logic, including `GatewayController` and various transport implementations.
*   **Key Files**: `gateway/controller.py` [], `gateway/transports/` []
Sources: `gateway/controller.py`

### PromptJob / PromptQueue
`PromptJob` represents a request to the hosted gateway to process a prompt. `PromptQueue` is the mechanism used to queue these jobs for asynchronous processing by `PromptWorker` instances, ensuring efficient handling of incoming requests.
*   **Implementation**: Found in `gateway/web/prompt_routes.py` and `gateway/web/prompt_worker.py`.
*   **Key Files**: `gateway/web/prompt_routes.py` [], `gateway/web/prompt_worker.py` []
Sources: `gateway/web/prompt_routes.py`

### ScheduledTask / TaskKind / ExecutionClaim
`ScheduledTask` is a definition of a task to be executed at a future time or on a recurring schedule. `TaskKind` categorizes these tasks (e.g., `CRON`, `LOOP`). An `ExecutionClaim` is a lease acquired by a scheduler instance to execute a specific task, preventing duplicate runs in a distributed environment.
*   **Implementation**: Defined and managed within `infrastructure/scheduling/scheduler/`.
*   **Key Files**: `infrastructure/scheduling/scheduler/runner.py` [], `infrastructure/scheduling/scheduler/storage/task_store.py` []
Sources: `infrastructure/scheduling/scheduler/runner.py`, `infrastructure/scheduling/scheduler/storage/task_store.py`

### Manual Loop
A type of scheduled task that represents a recurring workflow or skill execution, often initiated or configured by a user. These loops continuously monitor conditions or perform actions based on a defined schedule or trigger.
*   **Implementation**: Managed by `infrastructure/scheduling/scheduler/loops.py`. Examples include `pr-ci` or `main-ci` loops.
*   **Key File**: `infrastructure/scheduling/scheduler/loops.py` []
Sources: `infrastructure/scheduling/scheduler/loops.py`

### CI Repair Loop
A specialized manual loop designed to automatically detect, diagnose, and attempt to fix CI failures. It monitors CI pipelines, identifies root causes, and can trigger `ci_fix` actions.
*   **Implementation**: Part of the `ci_repair_loop` system, often involving `tools/ci_fix/`.
*   **Key File**: `tools/ci_fix/` []
Sources: `tools/ci_fix/`

### ci_fix ship
The final stage of the CI repair process where a proposed fix (generated by `ci_fix`) is applied, tested, and potentially merged back into the codebase. This involves verification steps to ensure the fix is effective.
*   **Implementation**: Handled by the `ci_fix` tool and its associated workflows.
*   **Key File**: `tools/ci_fix/` []
Sources: `tools/ci_fix/`

### BootStep
A discrete stage in the `configure_process` lifecycle, executed during application startup. Each `BootStep` performs a specific initialization task, such as loading environment variables, setting up logging, or verifying tool availability.
*   **Implementation**: Defined in `bootstrap/adapters.py` and executed by `bootstrap/entrypoint.py`.
*   **Key Files**: `bootstrap/adapters.py` [], `bootstrap/entrypoint.py` []
Sources: `bootstrap/adapters.py`

### Process Profile
A configuration that defines the capabilities and operational mode of an OpenSRE process. Examples include `CLI_PROFILE` (for command-line execution) or `GATEWAY_PROFILE` (for the hosted service), each enabling or disabling specific features like network access, shell execution, or UI components.
*   **Implementation**: Defined in `bootstrap/process_profile.py`.
*   **Key File**: `bootstrap/process_profile.py` []
Sources: `bootstrap/process_profile.py`

### anonymous_id
A unique, non-personally identifiable identifier assigned to an OpenSRE installation. It's used for telemetry and usage analytics to track aggregate adoption and feature usage without identifying individual users.
*   **Implementation**: Managed by `infrastructure/analytics/install_state.py`.
*   **Key File**: `infrastructure/analytics/install_state.py` []
Sources: `infrastructure/analytics/install_state.py`

### Masking
The process of redacting sensitive information (e.g., API keys, personal data) from logs, prompts, and outputs to prevent accidental exposure.
*   **Implementation**: Handled by `infrastructure/safety/masking.py`.
*   **Key File**: `infrastructure/safety/masking.py` []
Sources: `infrastructure/safety/masking.py`

### Guardrail Kill Switch
A safety mechanism that allows for immediate disabling of certain agent capabilities or features, typically in response to unexpected or undesirable behavior. It acts as an emergency stop.
*   **Implementation**: Part of the `infrastructure/safety/guardrails.py` system.
*   **Key File**: `infrastructure/safety/guardrails.py` []
Sources: `infrastructure/safety/guardrails.py`

### TurnPhase
A distinct stage within a single agent turn, such as `PLANNING`, `TOOL_EXECUTION`, `OBSERVATION`, or `RESPONSE_GENERATION`. Tracking turn phases helps in understanding agent progress and debugging.
*   **Implementation**: Used internally within the agent harness to manage turn flow.
*   **Key File**: `core/agent_harness/turns/orchestrator.py` []
Sources: `core/agent_harness/turns/orchestrator.py`

### CPR Sequences
An abbreviation for "Code, Plan, Review" sequences, referring to a common pattern in agentic workflows where the agent first generates code, then plans its execution, and finally reviews the outcome. This is a specific type of ReAct-like loop.
*   **Implementation**: Not explicitly a code entity, but a conceptual workflow pattern guided by skills and agent reasoning.
*   **Key File**: `core/agent_harness/prompts/skills/` (skills often embody these sequences) []
Sources: `core/agent_harness/prompts/skills/`

### Install Channel / Origin
The source or method through which OpenSRE was installed. Examples include `release` (stable builds), `main` (rolling development builds), or `dev` (local source checkout). This information can influence updates and feature availability.
*   **Implementation**: Tracked by `infrastructure/analytics/install_state.py` and used in release workflows.
*   **Key Files**: `infrastructure/analytics/install_state.py` [], `.github/workflows/release.yml` []
Sources: `infrastructure/analytics/install_state.py`, `.github/workflows/release.yml`

## Core Concepts

### 8-Package Tier System
The architectural framework of OpenSRE, enforcing strict import boundaries via `.importlinter.strict`. The tiers progress from low-level configuration to high-level surfaces.
*   **Tiers**: `config` → `core`/`infrastructure` → `tools`/`integrations` → `bootstrap` → `surfaces`/`gateway`.
*   **Key File**: `.importlinter.strict` [CI.yml:81-83](), [AGENTS.md:18-18]()

### ReAct Loop
The "Reason-Act" pattern where the agent thinks, selects a tool, observes the output, and repeats until a diagnosis is reached. In OpenSRE, this is orchestrated by the `Agent` and its host.
*   **Implementation**: Managed in `core/agent/react_loop.py` and limited by `MAX_INVESTIGATION_LOOPS`.
*   **Key Files**: `core/agent/react_loop.py` [], [core/agent_harness/AGENTS.md:3-7](), [config/constants/investigation.py:50]()

### AgentSession & HeadlessAgent
The `AgentSession` is the primary entry point for running investigations, while `HeadlessAgent` is the decoupled execution model that can run without a TTY.
*   **Implementation**: `AgentSession` manages the lifecycle (start, chat, investigate), while `HeadlessAgent` handles the turn-based logic.
*   **Key Files**: `core/agent_harness/session/` [], `core/agent_harness/turns/headless_agent.py` [], [core/agent_harness/AGENTS.md:11-28]()

### PromptEnvelope & PromptTier
The prompt assembly system that categorizes instructions by volatility to optimize LLM caching (e.g., Anthropic cache markers).
*   **Tiers**: `STABLE`, `CONTEXT`, `VOLATILE`, `EPHEMERAL`.
*   **Key Files**: `core/agent_harness/prompts/kernel/envelope.py` [], `core/agent_harness/prompts/action/assemble.py` []

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **MCP Bridge** | Model Context Protocol bridge. Allows OpenSRE to use tools from external MCP servers (e.g., GitHub, PostHog, Sentry). | [config/constants/github.py:26]() |
| **Evidence Mapper** | A framework for normalizing raw tool outputs into structured investigation evidence. | [core/agent_harness/turns/evidence_kind.py:52-58]() |
| **TurnConcurrencyGate** | A mechanism to manage process-level vs session-level concurrency in the gateway. | [gateway/README.md]() |
| **WAL Recovery** | Write-Ahead Log recovery. Reconstructing session state from JSONL snapshots after a crash. | [core/agent_harness/session/persistence/]() |
| **Netrunner Verbs** | The internal vocabulary for REPL spinner animations and status updates. | [surfaces/interactive_shell/runtime/]() |
| **Plan_only Latch** | A mode where the agent generates an investigation plan without executing tools. | [core/agent_harness/task_plan/prompt.py]() |

---

## System Architecture Mapping

### ReAct Turn Execution Flow
This diagram maps the natural language "Investigate this alert" to the specific code entities handling the ReAct loop and tool execution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / Alert"]
        InvestigationLoop["Investigation Loop"]
        RCAReport["RCA Report"]
    end

    subgraph "Code Entity Space"
        AgentSessionInvestigate["core/agent_harness/session/AgentSession.investigate()"]
        RunTurn["core/agent_harness/turns/action_driver.py:run_turn()"]
        AssembleActionPrompt["core/agent_harness/prompts/action/text.py:build_action_system_prompt_envelope()"]
        ToolDecorator["core/tool_framework/tool_decorator.py:@tool"]
        TurnSnapshot["core/agent_harness/turns/turn_snapshot.py:TurnSnapshot"]
    end

    UserPrompt --> AgentSessionInvestigate
    AgentSessionInvestigate --> RunTurn
    RunTurn --> AssembleActionPrompt
    AssembleActionPrompt --> ToolDecorator
    ToolDecorator --> RunTurn
    RunTurn --> TurnSnapshot
    TurnSnapshot --> RCAReport
```
**Sources**: [core/agent_harness/turns/action_driver.py:1-11](), [core/agent_harness/prompts/action/text.py:41-43](), [CONTRIBUTING.md:87-101]()

### Integration Resolution Logic
This diagram illustrates how a service name (e.g., "Grafana") is resolved into a configured client using the Integration Registry.

```mermaid
graph LR
    subgraph "Natural Language Space"
        ServiceName["Service Name (e.g., 'Grafana')"]
    end

    subgraph "Resolution Pipeline"
        IntegrationRegistry["integrations/registry.py:IntegrationRegistry"]
        CatalogImpl["integrations/_catalog_impl.py:IntegrationCatalog"]
        ResolveIntegration["integrations/_catalog_impl.py:resolve_integration()"]
    end

    subgraph "Configuration Storage"
        LocalStore["~/.opensre/integrations.json (Local Store)"]
        EnvVars["config/constants/ (Environment Variables)"]
    end

    ServiceName --> IntegrationRegistry
    IntegrationRegistry --> CatalogImpl
    CatalogImpl --> ResolveIntegration
    LocalStore --> ResolveIntegration
    EnvVars --> ResolveIntegration
```
**Sources**: [integrations/_catalog_impl.py:1-20](), [integrations/registry.py:1-10](), [README.md:131-135]()

---

## Domain Concepts

### Synthetic RCA Suites
Benchmarks like `hermes_rca` or `rds_postgres` that use mock backends to evaluate agent accuracy.
*   **Implementation**: Scored on Axis 1 (Efficiency) and Axis 2 (Accuracy).
*   **Key Files**: `tests/synthetic/` [], [README.md:79-81](), [Makefile:132-143]()

### CloudOpsBench
A specialized benchmark framework for cloud infrastructure incidents.
*   **Implementation**: Uses `bench_agent` and `scoring` modules to evaluate performance against the `cloud-ops-bench-dataset`.
*   **Key File**: `tests/benchmarks/cloudopsbench/` [Makefile:145-154]()

### Duration-Balanced Sharding
A CI optimization technique that uses `pytest-file-durations.json` to split tests into equal-time shards.
*   **Implementation**: Orchestrated by `ci_sharding.py` in the GitHub Actions workflow.
*   **Key File**: `.github/workflows/ci.yml` [CI.yml:152-154]()

---

**Sources**:
*   [README.md:65-85]() (Project purpose and benchmarks)
*   [core/agent_harness/AGENTS.md:1-105]() (Harness architecture and session rules)
*   [AGENTS.md:1-60]() (General development conventions and package rules)
*   [CI.yml:1-203]() (CI structure and sharding)
*   [Makefile:1-163]() (Commands and benchmarks)
*   [integrations/_catalog_impl.py:1-250]() (Integration constants and resolution)
*   [CONTRIBUTING.md:72-102]() (Tool development patterns)
*   [docs/configuration/environment-variables.mdx:1-195]() (Configuration and reasoning effort)