# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/free-claude-code-wordmark-dark.svg](assets/free-claude-code-wordmark-dark.svg)
- [assets/free-claude-code-wordmark-light.svg](assets/free-claude-code-wordmark-light.svg)
- [assets/how-it-works.mmd](assets/how-it-works.mmd)
- [assets/how-it-works.svg](assets/how-it-works.svg)
- [pyproject.toml](pyproject.toml)
- [smoke/lib/config.py](smoke/lib/config.py)
- [src/free_claude_code/assets/app-icon.icns](src/free_claude_code/assets/app-icon.icns)
- [src/free_claude_code/assets/app-icon.ico](src/free_claude_code/assets/app-icon.ico)
- [src/free_claude_code/assets/app-icon.png](src/free_claude_code/assets/app-icon.png)
- [src/free_claude_code/assets/app-icon.svg](src/free_claude_code/assets/app-icon.svg)
- [src/free_claude_code/cli/desktop_assets.py](src/free_claude_code/cli/desktop_assets.py)
- [src/free_claude_code/config/admin/provider_manifest.py](src/free_claude_code/config/admin/provider_manifest.py)
- [src/free_claude_code/config/provider_catalog.py](src/free_claude_code/config/provider_catalog.py)
- [src/free_claude_code/config/settings.py](src/free_claude_code/config/settings.py)
- [src/free_claude_code/providers/openai_chat/profiles.py](src/free_claude_code/providers/openai_chat/profiles.py)
- [tests/contracts/test_provider_catalog_order.py](tests/contracts/test_provider_catalog_order.py)
- [tests/contracts/test_smoke_config.py](tests/contracts/test_smoke_config.py)
- [tests/providers/test_provider_runtime.py](tests/providers/test_provider_runtime.py)
- [uv.lock](uv.lock)

</details>



**Free Claude Code** (FCC) is an independent local proxy that connects coding agent harnesses (such as Claude Code, Codex, Pi, OpenCode, Cline, Aider, and others) to a wide variety of upstream AI providers [README.md:28-29](). FCC provides native streaming, tool usage, and interleaved thinking across 61 supported providers, unlocking high-performance local routing and extensive fallback support [README.md:28-44]().

## Four Wire Protocols

FCC abstracts multiple upstream and client wire protocols, transparently translating requests across four primary interfaces:
1. **Anthropic Messages API** (`/v1/messages`): Primary protocol used by Claude Code and native Anthropic harnesses [README.md:32]().
2. **OpenAI Chat Completions API** (`/v1/chat/completions`): Standard OpenAI-compatible format supported by numerous downstream models and providers [README.md:32]().
3. **OpenAI Responses API** (`/v1/responses`): Advanced structured output and multi-turn response handling [README.md:32]().
4. **Gemini API** (`generateContent`): Google's native multimodal generation protocol [README.md:32]().

Sources: [README.md:28-32]()

## Runtime Surfaces

The runtime environment exposes several interconnected surfaces to manage execution, configuration, and monitoring:
- **HTTP Proxy**: A FastAPI-powered local server intercepting wire traffic and managing model routing [pyproject.toml:16-17]().
- **CLI Launchers**: Command-line wrapper entrypoints (`fcc-server`, `fcc-claude`, `fcc-codex`, etc.) that inject environment settings and point agent binaries at the local proxy [pyproject.toml:47-59]().
- **Admin UI & API**: A web management interface for configuring provider API keys, model bindings, and proxy parameters [README.md:104-115]().
- **Code Sessions**: Native browser-based repository exploration and interactive execution sessions [README.md:36]().
- **Messaging Bridge**: Telegram and Discord platform bots that drive autonomous managed agent sessions [README.md:36]().

Sources: [README.md:28-38](), [pyproject.toml:46-62]()

## Core Architecture

FCC acts as a translation and optimization middleware that preserves client-expected wire contracts while directing execution to optimal provider backends. The following diagram maps user intent and client requests to concrete codebase entities.

**Request Pipeline & Entity Mapping**
```mermaid
graph TD
    subgraph "Client Surface"
        CC["fcc-claude / fcc-codex"]
    end

    subgraph "API Layer (api/)"
        APP["api.app:create_app"]
        ROUTE_MSG["api.routes.messages:handle_messages"]
        ROUTE_RESP["api.routes.responses:handle_responses"]
        OPT["api.optimization_handlers:FastPathHandler"]
    end

    subgraph "Application Layer (application/)"
        ROUTER["application.model_router:ModelRouter"]
        EXEC["application.provider_executor:ProviderExecutor"]
        LEASE["application.runtime:ProviderGenerationLease"]
    end

    subgraph "Provider Layer (providers/)"
        PR_RUNTIME["providers.runtime:ProviderRuntime"]
        NIM["providers.nvidia_nim:NvidiaNimProvider"]
        OA_CHAT["providers.openai_chat:OpenAIChatProvider"]
    end

    CC -- "Wire Traffic" --> APP
    APP --> ROUTE_MSG & ROUTE_RESP
    ROUTE_MSG & ROUTE_RESP --> OPT
    OPT -- "Trivial Request" --> CC
    OPT -- "Complex Request" --> ROUTER
    ROUTER --> EXEC
    EXEC --> LEASE
    LEASE --> PR_RUNTIME
    PR_RUNTIME --> NIM & OA_CHAT
```
Sources: [src/free_claude_code/api/app.py:10-40](), [src/free_claude_code/application/provider_executor.py:15-30]()

## Messaging Subsystem

When deployed as a remote assistant via chat platforms, FCC orchestrates agent subprocesses through structured message trees and execution handlers.

**Messaging & Subprocess Architecture**
```mermaid
graph LR
    subgraph "Platform Adapters"
        DP["messaging.platforms.discord:DiscordPlatform"]
        TP["messaging.platforms.telegram:TelegramPlatform"]
    end

    subgraph "Workflow Orchestration"
        MH["messaging.handler:ClaudeMessageHandler"]
        MT["messaging.trees.tree:MessageTree"]
        TQ["messaging.trees.queue:TreeQueueManager"]
        WORKFLOW["messaging.workflow:MessagingWorkflow"]
    end

    subgraph "CLI Execution"
        MCSM["cli.managed.session_manager:ManagedClaudeSessionManager"]
        MCS["cli.managed.session:ManagedClaudeSession"]
    end

    DP & TP --> MH
    MH --> WORKFLOW
    WORKFLOW --> MT
    WORKFLOW --> TQ
    TQ --> MCSM
    MCSM --> MCS
    MCS -- "subprocess.Popen" --> BIN["claude"]
```
Sources: [src/free_claude_code/messaging/handler.py:10-50](), [src/free_claude_code/cli/managed/session.py:20-60]()

## Package Boundary Model

The codebase maintains a strict dependency hierarchy to enforce modularity and prevent circular imports:

| Package | Role | Allowed Dependencies |
| :--- | :--- | :--- |
| `config` | Settings schema, provider catalog, and constants | None |
| `core` | Protocol-neutral primitives (SSE streams, token counters, wire models) | None |
| `application` | Model routing, provider execution, and task control | `config`, `core` |
| `providers` | Concrete provider adapters and failure recovery logic | `application`, `config`, `core` |
| `api` | FastAPI route handlers, validation, and HTTP mapping | `application`, `config`, `core` |
| `runtime` | Process composition root, service lifespan, and startup wiring | All other packages |

Sources: [src/free_claude_code/config/settings.py:1-60](), [src/free_claude_code/config/provider_catalog.py:1-10]()

## Child Pages

For more comprehensive technical guidance, consult the child pages:
- **[Getting Started](#1.1)** — Installation guides (`install.sh`/`install.ps1`), process launchers (`fcc-server`, `fcc-desktop`, `fcc-doctor`), RTK and Headroom token tool integration, update scripts, and harness proxy configuration [README.md:58-166]().
- **[Configuration Reference](#1.2)** — Application settings schema, model tiers (Fable, Opus, Sonnet, Haiku), `MODEL_FALLBACKS`, provider catalog definitions, reasoning policies, rate limiters, environment migrations, and Admin configuration manifests [src/free_claude_code/config/settings.py:1-183](), [src/free_claude_code/config/provider_catalog.py:1-138]().

Sources: [README.md:58-166](), [src/free_claude_code/config/settings.py:1-183](), [src/free_claude_code/config/provider_catalog.py:1-138]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/ci-environment/action.yml](.github/actions/ci-environment/action.yml)
- [.github/workflows/post-merge.yml](.github/workflows/post-merge.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/version-policy.yml](.github/workflows/version-policy.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/uninstall.ps1](scripts/uninstall.ps1)
- [scripts/uninstall.sh](scripts/uninstall.sh)
- [scripts/update/fcc-update](scripts/update/fcc-update)
- [scripts/update/fcc-update.cmd](scripts/update/fcc-update.cmd)
- [smoke/installers/test_installers.py](smoke/installers/test_installers.py)
- [smoke/installers/test_update_wrapper.py](smoke/installers/test_update_wrapper.py)
- [tests/contracts/test_uv_policy.py](tests/contracts/test_uv_policy.py)

</details>



## Purpose and Scope

This page covers the technical onboarding process for **Free Claude Code (FCC)**. It details platform-specific automated installation and uninstallation scripts (`install.sh`, `install.ps1`, `uninstall.sh`, `uninstall.ps1`), core runtime entry points (`fcc-server`, `fcc-desktop`, `fcc-doctor`), agent selection mechanisms, RTK and Headroom token optimization tool integration, automated update wrappers, and how coding agent harnesses are pointed at the local proxy server.

---

## 1. Automated Installation & Uninstallation

Free Claude Code is distributed as a Python package managed via `uv`. The automated installation scripts handle toolchain validation, environment preparation, package installation, and optional agent or token-tool verification.

### Installation Scripts
*   **POSIX (Linux/macOS)**: `scripts/install.sh` [scripts/install.sh:1-80]()
*   **Windows**: `scripts/install.ps1` [scripts/install.ps1:1-99]()

Both scripts perform the following workflow:
1.  **Toolchain Pin Verification**: Pulls the minimum required Python version and `uv` requirements directly from `pyproject.toml` metadata [smoke/installers/test_installers.py:17-27]().
2.  **`uv` Tool Installation**: Registers `free-claude-code` as a managed `uv` tool [scripts/install.sh:267](), [scripts/install.ps1:348]().
3.  **Agent Discovery & Verification**: Automatically checks or provisions supported coding agent binaries [scripts/install.sh:23](), [scripts/install.ps1:64-83]().
4.  **Token Tooling Setup**: Optionally installs RTK and Headroom when requested [scripts/install.sh:40](), [scripts/install.ps1:4]().

### Uninstallation Scripts
*   **POSIX**: `scripts/uninstall.sh` [scripts/uninstall.sh:1-48]()
*   **Windows**: `scripts/uninstall.ps1` [scripts/uninstall.ps1:1-49]()

Uninstallation guards data integrity by ensuring no FCC processes are actively executing [scripts/uninstall.sh:129-140](), [scripts/uninstall.ps1:136-147](), cleans up editor integrations via `fcc-doctor` [scripts/uninstall.sh:195-204](), [scripts/uninstall.ps1:205-223](), uninstalls the `uv` tool [scripts/uninstall.sh:164-187](), [scripts/uninstall.ps1:178-203](), and purges the `~/.fcc/` home state directory.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserInstall["User Runs Install Script"] --> ScriptExec["install.sh / install.ps1"]
    end

    subgraph "CodeEntitySpace"
        ScriptExec --> ReadMeta["pyproject.toml (Read Toolchain)"]
        ReadMeta --> UvTool["uv tool install free-claude-code"]
        UvTool --> BinCheck["Verify fcc-* Entry Points"]
    end

    subgraph "Uninstallation"
        UserUninstall["User Runs Uninstall Script"] --> UninstExec["uninstall.sh / uninstall.ps1"]
        UninstExec --> CheckProc["assert_no_fcc_processes_running"]
        CheckProc --> CleanInt["fcc-doctor --disconnect-integrations"]
        CleanInt --> UvUninst["uv tool uninstall free-claude-code"]
    end
```

Sources: [scripts/install.sh:1-80](), [scripts/install.ps1:1-99](), [scripts/uninstall.sh:1-48](), [scripts/uninstall.ps1:1-49](), [smoke/installers/test_installers.py:17-27]()

---

## 2. Core CLI Tools (`fcc-server`, `fcc-desktop`, `fcc-doctor`)

Once installed, the `uv` tool bin exposes several primary management executables:

*   `fcc-server`: Starts the FastAPI proxy backend. It initializes `ServerSupervisor`, monitors configuration changes, and binds to loopback ports [tests/cli/test_entrypoints.py:171-183]().
*   `fcc-desktop`: Launches the cross-platform system tray application (`free_claude_code.cli.desktop_entrypoint`) for headless or desktop-integrated process control [tests/cli/test_entrypoints.py:75-77]().
*   `fcc-doctor`: Diagnostic utility that validates credentials, verifies local provider status probes [tests/cli/test_entrypoints.py:78](), and removes editor/app integration hooks upon request [scripts/uninstall.sh:195-204](), [scripts/uninstall.ps1:205-223]().

Sources: [scripts/install.sh:23](), [scripts/install.ps1:64-83](), [tests/cli/test_entrypoints.py:55-183](), [scripts/uninstall.sh:195-204]()

---

## 3. Agent Selection & Pointing Agents at the Proxy

Free Claude Code provides specialized launcher wrappers (`fcc-*`) for various coding agents [scripts/install.sh:23](), [scripts/install.ps1:64-83](). These wrappers configure environment variables (`ANTHROPIC_BASE_URL`, `OPENAI_BASE_URL`, `NO_PROXY`, and authentication tokens) to transparently redirect agent traffic through the local proxy server.

### Launcher Inventory
| Command | Wrapped Agent | Wire Protocol |
| :--- | :--- | :--- |
| `fcc-claude` | Claude Code CLI | Anthropic Messages [tests/cli/test_entrypoints.py:64]() |
| `fcc-codex` | Codex CLI | OpenAI Responses [tests/cli/test_entrypoints.py:65]() |
| `fcc-pi` | Pi CLI | Anthropic Messages [tests/cli/test_entrypoints.py:66]() |
| `fcc-opencode`| OpenCode CLI | OpenAI Responses [tests/cli/test_entrypoints.py:67]() |
| `fcc-aider` | Aider | Anthropic Messages [tests/cli/test_entrypoints.py:73]() |

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserAgent["User Invokes Agent Launcher"] --> Launcher["fcc-claude / fcc-codex"]
    end

    subgraph "CodeEntitySpace"
        Launcher --> InjectEnv["Inject ANTHROPIC_BASE_URL / OPENAI_BASE_URL"]
        InjectEnv --> SpawnSub["ManagedClaudeSession / Subprocess"]
        SpawnSub --> ProxyRoute["api.routes (FastAPI)"]
        ProxyRoute --> ProviderExec["ProviderExecutor"]
    end
```

Sources: [scripts/install.sh:23](), [scripts/install.ps1:64-83](), [tests/cli/test_entrypoints.py:55-78]()

---

## 4. RTK + Headroom Token Tooling

Users can opt into advanced token optimization during installation by passing `-RtkHeadroom` (PowerShell) [scripts/install.ps1:4-32]() or `--rtk-headroom` (POSIX) [scripts/install.sh:40](). 

*   **RTK (Reasoning Tool Kit)**: Pinned at version `0.44.2` [scripts/install.sh:18](), [scripts/install.ps1:31](), downloaded from official GitHub releases [scripts/install.sh:20](), [scripts/install.ps1:33]().
*   **Headroom**: Installed via `uv` using the pinned spec `headroom-ai[mcp]==0.40.0` [scripts/install.sh:19](), [scripts/install.ps1:32]().

These packages integrate into the agent execution pipeline to compact context, filter redundant tool outputs, and enforce strict token budgets prior to proxy ingestion.

Sources: [scripts/install.sh:18-40](), [scripts/install.ps1:4-34]()

---

## 5. Update Wrappers

Automated updates are supported via lightweight wrapper scripts placed in the installation bin path:
*   **POSIX**: `scripts/update/fcc-update` invokes the remote installer with the `--update` flag [scripts/update/fcc-update:1-4]().
*   **Windows**: `scripts/update/fcc-update.cmd` executes PowerShell to fetch and run `install.ps1 -Update` [scripts/update/fcc-update.cmd:1-7]().

These wrappers check current installed versions against upstream releases and skip re-installation if the local tool environment is already up-to-date.

Sources: [scripts/update/fcc-update:1-4](), [scripts/update/fcc-update.cmd:1-7]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [smoke/lib/config.py](smoke/lib/config.py)
- [src/free_claude_code/application/routing.py](src/free_claude_code/application/routing.py)
- [src/free_claude_code/config/admin/manifest.py](src/free_claude_code/config/admin/manifest.py)
- [src/free_claude_code/config/admin/persistence.py](src/free_claude_code/config/admin/persistence.py)
- [src/free_claude_code/config/admin/provider_manifest.py](src/free_claude_code/config/admin/provider_manifest.py)
- [src/free_claude_code/config/constants.py](src/free_claude_code/config/constants.py)
- [src/free_claude_code/config/env_migrations.py](src/free_claude_code/config/env_migrations.py)
- [src/free_claude_code/config/model_refs.py](src/free_claude_code/config/model_refs.py)
- [src/free_claude_code/config/provider_catalog.py](src/free_claude_code/config/provider_catalog.py)
- [src/free_claude_code/config/settings.py](src/free_claude_code/config/settings.py)
- [src/free_claude_code/providers/openai_chat/profiles.py](src/free_claude_code/providers/openai_chat/profiles.py)
- [tests/api/test_openai_responses.py](tests/api/test_openai_responses.py)
- [tests/application/test_routing.py](tests/application/test_routing.py)
- [tests/config/test_env_migrations.py](tests/config/test_env_migrations.py)
- [tests/contracts/test_provider_catalog_order.py](tests/contracts/test_provider_catalog_order.py)
- [tests/contracts/test_smoke_config.py](tests/contracts/test_smoke_config.py)
- [tests/providers/test_provider_runtime.py](tests/providers/test_provider_runtime.py)
- [uv.lock](uv.lock)

</details>



This page documents the configuration subsystem of Free Claude Code (`free-claude-code`), covering the validated Pydantic settings schema, model tier routing (Fable, Opus, Sonnet, Haiku), fallback decision logic, the neutral provider catalog, reasoning policies, network proxies, rate limits, environment migrations, system constants and paths, and the Admin configuration manifest paired with managed `.env` persistence.

---

## Overview and Environment Files

The proxy's configuration is centralized in the `Settings` model defined in `src/free_claude_code/config/settings.py` [src/free_claude_code/config/settings.py:60-129](). Settings are loaded, validated, and composed from three distinct precedence levels managed by `compose_settings_snapshot` in `src/free_claude_code/config/loader.py`:

1. **Default Values**: Hardcoded fallback values defined within the `Settings` class fields [src/free_claude_code/config/settings.py:60-129]().
2. **Managed `.env`**: Persistent configuration stored at `~/.config/free-claude-code/.env` (or platform equivalent), typically written via the Admin UI persistence layer [src/free_claude_code/config/admin/persistence.py]().
3. **Process Environment**: Direct operating system environment variables or local `.env` files present in the current working directory, which override all lower tiers [src/free_claude_code/config/loader.py]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1["Default Settings"]
        N2["Managed .envPersistence"]
        N3["Process Environment OS Envs"]
    end

    subgraph "CodeEntitySpace"
        L["src/free_claude_code/config/loader.py :: compose_settings_snapshot"]
        S["src/free_claude_code/config/settings.py :: Settings"]
        R["src/free_claude_code/application/runtime.py :: ApplicationRuntime"]
    end

    N1 --> L
    N2 --> L
    N3 --> L
    L -->|"Pydantic Validation"| S
    S -->|"Validated Snapshot"| R

    subgraph "DownstreamConsumers"
        MR["src/free_claude_code/application/routing.py :: ModelRouter"]
        PE["src/free_claude_code/application/executor.py :: ProviderExecutor"]
        PAC["src/free_claude_code/providers/admission.py :: ProviderAdmissionController"]
    end

    R --> MR
    R --> PE
    R --> PAC
```
**Sources:** [src/free_claude_code/config/loader.py](), [src/free_claude_code/config/settings.py:60-129](), [src/free_claude_code/application/runtime.py]()

---

## Model Tiers & Model Fallbacks

Coding agent harnesses (such as Claude Code) issue requests referencing specific Anthropic model tiers (Opus, Sonnet, Haiku, and Fable). The `ModelRouter` translates these incoming requests into concrete backend provider models using the format `provider_type/model/name` [src/free_claude_code/config/settings.py:47-57]().

| Variable | Description | Default |
| :--- | :--- | :--- |
| `MODEL` | Default fallback model when no tier override applies [src/free_claude_code/config/settings.py:60-183]() | `nvidia_nim/meta/llama3` |
| `MODEL_FABLE` | Tier override for Fable requests [src/free_claude_code/config/settings.py:96-98]() | `None` (Falls back to `MODEL`) |
| `MODEL_OPUS` | Tier override for Opus requests [src/free_claude_code/config/settings.py:101-106]() | `None` (Falls back to `MODEL`) |
| `MODEL_SONNET` | Tier override for Sonnet requests [src/free_claude_code/config/settings.py:109-114]() | `None` (Falls back to `MODEL`) |
| `MODEL_HAIKU` | Tier override for Haiku requests [src/free_claude_code/config/settings.py:117-122]() | `None` (Falls back to `MODEL`) |
| `MODEL_FALLBACKS` | Ordered list of models tried sequentially if primary provider execution fails before output generation [src/free_claude_code/config/settings.py:125-137]() | `None` |

### Validation Rules
- All model references are validated via `_validate_model_ref`, ensuring they contain a valid `provider_id` prefix matching either a supported catalog entry or a custom provider definition [src/free_claude_code/config/settings.py:47-128]().
- `MODEL_FALLBACKS` supports specifying individual API key indices per fallback entry, ensuring safety checks verify that enough keys are configured [src/free_claude_code/config/settings.py:111-128]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        REQ["MessagesRequest Client Request"]
        ROUTER["src/free_claude_code/application/routing.py :: ModelRouter"]
        SET["src/free_claude_code/config/settings.py :: Settings"]
        FB["src/free_claude_code/config/model_refs.py :: ModelFallbacks"]
        EXEC["src/free_claude_code/application/executor.py :: ProviderExecutor"]
    end

    REQ --> ROUTER
    ROUTER --> SET
    SET -->|"Tier Mapping (Fable/Opus/Sonnet/Haiku)"| FB
    FB -->|"Fallback Sequence"| EXEC
```
**Sources:** [src/free_claude_code/config/settings.py:47-137](), [src/free_claude_code/config/model_refs.py](), [src/free_claude_code/application/routing.py]()

---

## Provider Catalog & Admission Control

The neutral provider catalog defines metadata for all supported upstream backends without importing concrete provider adapter implementations, satisfying strict import boundaries [src/free_claude_code/config/provider_catalog.py:1-837](). Each entry specifies its default base URL, authentication type (`Configuration` vs `Connected Account`), credential attribute, and proxy settings.

```mermaid
classDiagram
    class ProviderDescriptor {
        +str provider_id
        +str display_name
        +ProviderAuthKind auth_kind
        +str credential_env
        +str default_base_url
        +configuration_attrs()
    }
    class ProviderCatalog {
        +dict PROVIDER_CATALOG
        +tuple SUPPORTED_PROVIDER_IDS
    }
    class ProviderAdmissionController {
        +acquire()
        +release()
    }
    
    ProviderCatalog --> ProviderDescriptor : "contains"
    ProviderDescriptor --> ProviderAdmissionController : "governs limits"

    note for ProviderDescriptor "src/free_claude_code/config/provider_catalog.py"
    note for ProviderAdmissionController "src/free_claude_code/providers/admission.py"
```

**Sources:** [src/free_claude_code/config/provider_catalog.py:1-837](), [src/free_claude_code/providers/admission.py]()

---

## ReasoningPolicy & Reasoning Preferences

The `ReasoningPolicy` governs how "thinking" or reasoning tokens are encoded for models supporting chain-of-thought outputs (e.g., DeepSeek R1, NVIDIA NIM, or Anthropic native models) [src/free_claude_code/config/reasoning.py]().

| Variable | Description | Options |
| :--- | :--- | :--- |
| `REASONING_POLICY` | Global default effort across unmapped routes [src/free_claude_code/config/admin/manifest.py:139-150]() | `off`, `from_client`, `low`, `medium`, `high`, `max` |
| `REASONING_FABLE` | Fable-tier reasoning effort override [src/free_claude_code/config/admin/manifest.py:152-158]() | `inherit`, `off`, `from_client`, `low`, `medium`, `high`, `max` |
| `REASONING_OPUS` | Opus-tier reasoning effort override [src/free_claude_code/config/admin/manifest.py:160-166]() | `inherit`, `off`, `from_client`, `low`, `medium`, `high`, `max` |
| `REASONING_SONNET` | Sonnet-tier reasoning effort override [src/free_claude_code/config/admin/manifest.py:168-174]() | `inherit`, `off`, `from_client`, `low`, `medium`, `high`, `max` |
| `REASONING_HAIKU` | Haiku-tier reasoning effort override [src/free_claude_code/config/admin/manifest.py:176-182]() | `inherit`, `off`, `from_client`, `low`, `medium`, `high`, `max` |

**Sources:** [src/free_claude_code/config/reasoning.py](), [src/free_claude_code/config/admin/manifest.py:139-182]()

---

## Rate Limiting, Concurrency, and Timeouts

Upstream providers are protected against flooding through admission controllers and sliding-window limiters.

- **Rate Limits**: `PROVIDER_RATE_LIMIT` and `PROVIDER_RATE_WINDOW` govern sliding-window quotas per provider [src/free_claude_code/config/admin/manifest.py:206-218]().
- **Concurrency**: `PROVIDER_MAX_CONCURRENCY` restricts active concurrent streams.
- **HTTP Timeouts**: `HTTP_CONNECT_TIMEOUT`, `HTTP_READ_TIMEOUT`, `HTTP_WRITE_TIMEOUT`, and `PROVIDER_PROGRESS_TIMEOUT` control transport-level connection boundaries and chunk pacing [src/free_claude_code/config/constants.py]().

**Sources:** [src/free_claude_code/config/constants.py](), [src/free_claude_code/config/admin/manifest.py:206-218]()

---

## Environment Migrations & Constants / Paths

The proxy manages backward compatibility through automated environment migrations (`src/free_claude_code/config/env_migrations.py`), ensuring deprecated or renamed variables are correctly mapped when loading older configuration snapshots. Paths and layout directories (`.fcc`) are centralized in `src/free_claude_code/config/paths.py`.

**Sources:** [src/free_claude_code/config/env_migrations.py](), [src/free_claude_code/config/paths.py]()

---

## Admin Config Manifest & Managed `.env` Persistence

The Admin UI constructs its control panel dynamically using `ConfigSectionSpec` and `ConfigFieldSpec` objects defined in `src/free_claude_code/config/admin/manifest.py` and `src/free_claude_code/config/admin/specs.py`. Persistence backends write modified fields directly to the managed `.env` store via `src/free_claude_code/config/admin/persistence.py`. Fields are explicitly annotated to distinguish between hot-apply parameters (such as `MODEL`) and those requiring server restarts (such as `PROXY_AUTH_ENABLED` or `OPENAI_PROXY`) [src/free_claude_code/config/admin/manifest.py:184-191]().

**Sources:** [src/free_claude_code/config/admin/manifest.py](), [src/free_claude_code/config/admin/specs.py](), [src/free_claude_code/config/admin/persistence.py]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/free_claude_code/api/app.py](src/free_claude_code/api/app.py)
- [src/free_claude_code/api/request_outcomes.py](src/free_claude_code/api/request_outcomes.py)
- [src/free_claude_code/api/response_streams.py](src/free_claude_code/api/response_streams.py)
- [src/free_claude_code/core/anthropic/stream_contracts.py](src/free_claude_code/core/anthropic/stream_contracts.py)
- [src/free_claude_code/core/anthropic/streaming/decoder.py](src/free_claude_code/core/anthropic/streaming/decoder.py)
- [src/free_claude_code/core/request_outcomes.py](src/free_claude_code/core/request_outcomes.py)
- [src/free_claude_code/providers/anthropic_messages/transport.py](src/free_claude_code/providers/anthropic_messages/transport.py)
- [src/free_claude_code/providers/gemini/transport.py](src/free_claude_code/providers/gemini/transport.py)
- [src/free_claude_code/providers/openai_chat/transport.py](src/free_claude_code/providers/openai_chat/transport.py)
- [src/free_claude_code/providers/openai_responses/transport.py](src/free_claude_code/providers/openai_responses/transport.py)
- [src/free_claude_code/providers/openai_stream.py](src/free_claude_code/providers/openai_stream.py)
- [src/free_claude_code/providers/stream_failure_resolution/__init__.py](src/free_claude_code/providers/stream_failure_resolution/__init__.py)
- [src/free_claude_code/providers/stream_failure_resolution/decision.py](src/free_claude_code/providers/stream_failure_resolution/decision.py)
- [tests/api/test_request_outcomes.py](tests/api/test_request_outcomes.py)
- [tests/contracts/test_import_boundaries.py](tests/contracts/test_import_boundaries.py)
- [tests/core/anthropic/test_sse_decoder.py](tests/core/anthropic/test_sse_decoder.py)
- [tests/providers/test_sdk_stream_lifecycle.py](tests/providers/test_sdk_stream_lifecycle.py)
- [tests/providers/test_stream_failure_resolution.py](tests/providers/test_stream_failure_resolution.py)

</details>



## Purpose and Scope

This page provides an architectural overview of the Free Claude Code proxy request pipeline. It details how agent client requests flow from ingress through the FastAPI proxy layer, application model routing, request optimization, protocol translation, and out to backend LLM providers. As a parent page, it introduces the core architectural packages and layers, linking to detailed child pages for deeper technical reference.

Sources: [tests/contracts/test_import_boundaries.py:13-32](), [src/free_claude_code/api/app.py:1-63]()

---

### Request Pipeline Overview

The system operates through a multi-layered pipeline that handles everything from local request optimization to complex tool-call parsing, stream adaptation, and model fallback orchestration.

#### High-Level Data Flow
The following diagram illustrates the path of a request from the user's terminal, IDE, or messaging app through the proxy layers to the final LLM provider.

**Diagram: Request Flow from Clients to Providers**
```mermaid
flowchart TD
    subgraph "ClientSpace"["Client Space"]
        [CLI]["fcc-claude / fcc-codex / fcc-pi"]
        [IDE]["VSCode / JetBrains Extensions"]
        [MSG]["Messaging (Discord / Telegram)"]
    end

    subgraph "APILayer"["API Layer (api/)"]
        [ROUTES]["api/routes.py: /v1/messages"]
        [HANDLERS]["api/handlers/: MessagesHandler"]
        [FASTPATH]["api/optimization_handlers.py"]
    end

    subgraph "ApplicationLayer"["Application Layer (application/)"]
        [EXECUTOR]["application/execution.py: ProviderExecutor"]
        [ROUTER]["application/routing.py: ModelRouter"]
    end

    subgraph "RuntimeLayer"["Runtime Layer (runtime/)"]
        [LEASE]["runtime/generation.py: ProviderGenerationLease"]
        [PRUN]["runtime/provider_runtime.py: ProviderRuntime"]
    end

    subgraph "ProviderLayer"["Provider Layer (providers/)"]
        [OPENAI]["providers/openai_chat/: OpenAIChatProvider"]
        [NIM]["providers/nvidia_nim/: NvidiaNimProvider"]
    end

    [CLI] -->|HTTP| [ROUTES]
    [IDE] -->|HTTP| [ROUTES]
    [MSG] -->|CLI Subprocess| [CLI]
    
    [ROUTES] --> [HANDLERS]
    [HANDLERS] --> [FASTPATH]
    [HANDLERS] --> [ROUTER]
    [HANDLERS] --> [EXECUTOR]
    
    [EXECUTOR] --> [LEASE]
    [LEASE] --> [PRUN]
    [PRUN] --> [OPENAI]
    [PRUN] --> [NIM]
```
Sources: [src/free_claude_code/api/app.py:51-63](), [src/free_claude_code/api/routes.py:1-35]()

---

### Core Subsystems

#### 1. FastAPI Application & Lifecycle
The proxy is built on FastAPI (`create_app` in `src/free_claude_code/api/app.py:51`), utilizing an asynchronous lifecycle to manage provider runtimes and background tasks. The `ApplicationRuntime` orchestrates startup and shutdown, while runtime supervision handles hot-reloads via provider generation leases, allowing active streams to finish on old configurations while new requests use updated settings.

For details, see [FastAPI Application & Lifecycle](#2.1).

Sources: [src/free_claude_code/api/app.py:51-63](), [src/free_claude_code/api/response_streams.py:59-116]()

#### 2. API Routes & Request Handling
The `api/` package acts as the HTTP adapter. It hosts endpoints for `/v1/messages` (Anthropic), `/v1/responses` (OpenAI), `/v1/chat/completions`, Gemini ingress, and `/v1/models`. Handlers manage the transition from HTTP requests to internal application logic, including validation, token counting, auth middleware, and streaming response construction (`ManagedStreamingResponse`).

For details, see [API Routes & Request Handling](#2.2).

Sources: [src/free_claude_code/api/app.py:51-63](), [src/free_claude_code/api/response_streams.py:59-177]()

#### 3. Request Optimization (Fast-Path Handlers)
To reduce latency and save API quota, the proxy includes a detection and optimization layer that intercepts trivial requests (quota probes, title generation, suggestion mode, filepath extraction, and network probes), alongside inline system turns handling, bypassing remote provider calls entirely.

For details, see [Request Optimization (Fast-Path Handlers)](#2.3).

Sources: [src/free_claude_code/api/app.py:51-63]()

#### 4. Application Layer & Model Routing
The `application/` package acts as the dependency leaf. The `ModelRouter` maps abstract model tiers to provider references, while the `ProviderExecutor` orchestrates execution, reasoning policies, and error handling. This includes the `model_fallback` subsystem providing decision logic, commit-barrier semantics, and midstream fallback behavior.

For details, see [Application Layer & Model Routing](#2.4), and [Model Fallback & Commit Barriers](#2.4.1).

Sources: [tests/contracts/test_import_boundaries.py:13-32]()

#### 5. Web Server Tools
The `api/web_tools/` subsystem provides server-side `web_search` and `web_fetch` execution via `WebToolService`, runtime web tools clients, egress policies, and parsers controlled by `ENABLE_WEB_SERVER_TOOLS`.

For details, see [Web Server Tools](#2.5).

Sources: [tests/contracts/test_import_boundaries.py:13-32]()

#### 6. Protocol Translation Core (`core/`)
The `core/` package handles Anthropic message models and conversion, SSE building, decoding (`AnthropicSSEDecoder`), aggregation, stream ledgers, OpenAI Responses core structures, Gemini native request/response formatting, chat completions accounting, token estimation, and history replay.

For details, see [Protocol Translation Core (core/)](#2.6).

Sources: [src/free_claude_code/providers/gemini/transport.py:66-73](), [tests/contracts/test_import_boundaries.py:13-32]()

---

### System Entity Mappings

The following diagrams bridge the natural language concepts of the architecture to their concrete code entities.

**Diagram: Request Ingress and Routing Entity Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        direction TB
        [L1]["The Request Entrypoint"]
        [L2]["The FastAPI App Factory"]
        [L3]["The Model Decision Maker"]
        [L4]["The Provider Orchestrator"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        direction TB
        [E1]["api/routes.py"]
        [E2]["api/app.py: create_app"]
        [E3]["application/routing.py: ModelRouter"]
        [E4]["application/execution.py: ProviderExecutor"]
    end

    [L1] -.-> [E1]
    [L2] -.-> [E2]
    [L3] -.-> [E3]
    [L4] -.-> [E4]
```
Sources: [src/free_claude_code/api/app.py:51-63](), [src/free_claude_code/api/routes.py:1-35]()

**Diagram: Provider Transport and Stream Entity Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        direction TB
        [P1]["OpenAI Chat Transport"]
        [P2]["OpenAI Responses Transport"]
        [P3]["Anthropic Messages Transport"]
        [P4]["Gemini Native Transport"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        direction TB
        [C1]["providers/openai_chat/transport.py: OpenAIAsyncCredentialProvider"]
        [C2]["providers/openai_responses/transport.py: OpenAIResponsesTransport"]
        [C3]["providers/anthropic_messages/transport.py: AnthropicMessagesTransport"]
        [C4]["providers/gemini/transport.py: GeminiTransport"]
    end

    [P1] -.-> [C1]
    [P2] -.-> [C2]
    [P3] -.-> [C3]
    [P4] -.-> [C4]
```
Sources: [src/free_claude_code/providers/openai_chat/transport.py:1-139](), [src/free_claude_code/providers/openai_responses/transport.py:113-144](), [src/free_claude_code/providers/anthropic_messages/transport.py:161-184](), [src/free_claude_code/providers/gemini/transport.py:75-88]()

---

### Package Boundary Model

The codebase enforces a strict least-privilege dependency policy validated statically by import contract tests (`tests/contracts/test_import_boundaries.py`) [tests/contracts/test_import_boundaries.py:1-32]().

| Package | Responsibility | Direct Dependencies |
| :--- | :--- | :--- |
| `config` | Settings, logging, and provider catalogs. | `core` |
| `core` | Wire models, SSE logic, token counting, and traces. | None |
| `application` | Model routing, execution, and error definitions. | `config`, `core` |
| `messaging` | Remote agent bots and conversation tree state. | `core` |
| `providers` | Concrete provider adapters, transports, and attempt loops. | `application`, `config`, `core` |
| `api` | FastAPI routes, handlers, and response streaming. | `application`, `config`, `core` |
| `harnesses` | Agent process launch wrappers and config writers. | `application`, `config`, `core` |
| `cli` | Command-line interface entrypoints (`fcc-*`). | `application`, `config`, `core`, `harnesses` |
| `runtime` | Process composition, bootstrap, and diagnostics. | `api`, `application`, `cli`, `config`, `core`, `harnesses`, `messaging`, `providers` |

Sources: [tests/contracts/test_import_boundaries.py:13-32]()

---

# Page: FastAPI Application & Lifecycle

# FastAPI Application & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smoke/product/test_codex_modes_product_live.py](smoke/product/test_codex_modes_product_live.py)
- [src/free_claude_code/api/app.py](src/free_claude_code/api/app.py)
- [src/free_claude_code/api/request_outcomes.py](src/free_claude_code/api/request_outcomes.py)
- [src/free_claude_code/api/response_streams.py](src/free_claude_code/api/response_streams.py)
- [src/free_claude_code/cli/commands.py](src/free_claude_code/cli/commands.py)
- [src/free_claude_code/cli/uvicorn_server.py](src/free_claude_code/cli/uvicorn_server.py)
- [src/free_claude_code/config/paths.py](src/free_claude_code/config/paths.py)
- [src/free_claude_code/core/anthropic/stream_contracts.py](src/free_claude_code/core/anthropic/stream_contracts.py)
- [src/free_claude_code/core/anthropic/streaming/decoder.py](src/free_claude_code/core/anthropic/streaming/decoder.py)
- [src/free_claude_code/core/request_outcomes.py](src/free_claude_code/core/request_outcomes.py)
- [src/free_claude_code/runtime/asgi.py](src/free_claude_code/runtime/asgi.py)
- [src/free_claude_code/runtime/bootstrap.py](src/free_claude_code/runtime/bootstrap.py)
- [src/free_claude_code/runtime/sqlite_migrations/v0001_code_schema.py](src/free_claude_code/runtime/sqlite_migrations/v0001_code_schema.py)
- [src/free_claude_code/runtime/sqlite_migrations/v0002_code_permissions.py](src/free_claude_code/runtime/sqlite_migrations/v0002_code_permissions.py)
- [src/free_claude_code/runtime/sqlite_migrations/v0003_code_context_usage.py](src/free_claude_code/runtime/sqlite_migrations/v0003_code_context_usage.py)
- [tests/api/support.py](tests/api/support.py)
- [tests/api/test_app_lifespan_and_errors.py](tests/api/test_app_lifespan_and_errors.py)
- [tests/api/test_dependencies.py](tests/api/test_dependencies.py)
- [tests/api/test_request_outcomes.py](tests/api/test_request_outcomes.py)
- [tests/cli/test_entrypoints.py](tests/cli/test_entrypoints.py)
- [tests/cli/test_progressive_launch.py](tests/cli/test_progressive_launch.py)
- [tests/cli/test_server_logging.py](tests/cli/test_server_logging.py)
- [tests/cli/test_server_shutdown.py](tests/cli/test_server_shutdown.py)
- [tests/contracts/test_codex_smoke_storage.py](tests/contracts/test_codex_smoke_storage.py)
- [tests/core/anthropic/test_sse_decoder.py](tests/core/anthropic/test_sse_decoder.py)

</details>



This page details the initialization, execution, and termination phases of the Claude Code Proxy FastAPI application. It covers app construction in `src/free_claude_code/api/app.py` [src/free_claude_code/api/app.py:1-53](), the single-composition root bootstrap in `src/free_claude_code/runtime/bootstrap.py` [src/free_claude_code/runtime/bootstrap.py:44-104](), lifecycle orchestration via `ApplicationRuntime` and `RuntimeASGIApp` [src/free_claude_code/runtime/asgi.py](), provider generation leases for hot-reload [src/free_claude_code/runtime/provider_manager.py](), global exception handlers [src/free_claude_code/api/app.py:64-190](), and process management through `ServerSupervisor` [src/free_claude_code/cli/commands.py:133-164]().

---

## Application Construction & Bootstrap

The application uses a strict factory pattern. The composition root `build_asgi_app` [src/free_claude_code/runtime/bootstrap.py:44-104]() initializes logging [src/free_claude_code/config/logging_config.py](), authentication managers (`OpenAIAuthManager` [src/free_claude_code/runtime/bootstrap.py:55](), `CopilotAuthManager` [src/free_claude_code/runtime/bootstrap.py:56]()), database connections (`SQLiteDatabase` [src/free_claude_code/runtime/bootstrap.py:79]()), code session services (`CodeService` [src/free_claude_code/runtime/bootstrap.py:82]()), and constructs the `ApiServices` container [src/free_claude_code/runtime/bootstrap.py:96-102]() before passing it to `create_app` [src/free_claude_code/api/app.py:51]().

### Middleware Stack

`create_app` registers four core middleware components in the FastAPI/Starlette stack [src/free_claude_code/api/app.py:55-58]():

1. **`AdminNoStoreMiddleware`**: Injects cache-control headers preventing caching of administrative and stateful UI responses [src/free_claude_code/api/app.py:34]().
2. **`ClientRequestLifetimeMiddleware`**: Tracks active client connections and ensures request-scoped resource cleanup [src/free_claude_code/api/app.py:45]().
3. **`RequestOutcomeMiddleware`**: Captures request outcomes, latencies, and exit statuses for telemetry and logging [src/free_claude_code/api/app.py:46]().
4. **`RequestCorrelationMiddleware`**: Generates or extracts `request-id` headers and binds request context fields to `loguru` [src/free_claude_code/api/app.py:40-44](), [tests/api/test_app_lifespan_and_errors.py:12]().

**Title: Application Bootstrap and Construction Architecture**
```mermaid
graph TD
    Bootstrap["build_asgi_app()"] --> Auth["OpenAIAuthManager & CopilotAuthManager"]
    Bootstrap --> ProvMgr["ProviderRuntimeManager"]
    Bootstrap --> SQLite["SQLiteDatabase"]
    Bootstrap --> CodeSvc["CodeService"]
    Bootstrap --> ApiServ["ApiServices Container"]
    ApiServ --> CreateApp["create_app(services)"]
    CreateApp --> FastAPIInst["FastAPI Instance"]
    FastAPIInst --> MW1["AdminNoStoreMiddleware"]
    FastAPIInst --> MW2["ClientRequestLifetimeMiddleware"]
    FastAPIInst --> MW3["RequestOutcomeMiddleware"]
    FastAPIInst --> MW4["RequestCorrelationMiddleware"]
    FastAPIInst --> ASGIWrap["RuntimeASGIApp"]
```
Sources: [src/free_claude_code/runtime/bootstrap.py:44-104](), [src/free_claude_code/api/app.py:51-59]()

---

## ASGI Runtime & Lifecycle Integration

The ASGI entrypoint `RuntimeASGIApp` wraps the FastAPI application alongside the `ApplicationRuntime` coordinator [src/free_claude_code/runtime/asgi.py](), managing asynchronous lifecycle hooks (`startup` and `shutdown`).

### Startup & Shutdown Sequence

- **Startup (`ApplicationRuntime.start`)**:
  1. Warms referenced model caches via `provider_manager.warm_referenced_model_cache()` [src/free_claude_code/runtime/application.py:143]().
  2. Spawns background model list refreshing [src/free_claude_code/runtime/application.py:144]().
  3. Initializes messaging platform adapters (Telegram/Discord) if configured [src/free_claude_code/runtime/application.py:145]().
  4. Emits server starting log records containing the `instance_id` and package version [tests/api/test_app_lifespan_and_errors.py:56-98]().
- **Shutdown (`ApplicationRuntime.close`)**:
  1. Quiesces messaging flows and active task pools [src/free_claude_code/runtime/application.py:167]().
  2. Executes resource cleanup across `ProviderRuntimeManager`, active transcribers, and SQLite connection pools using best-effort error swallowing to guarantee comprehensive teardown [src/free_claude_code/runtime/application.py:55-85]().

Sources: [src/free_claude_code/runtime/application.py:55-175](), [tests/api/test_app_lifespan_and_errors.py:56-98]()

---

## Provider Generation Leases & Hot-Reload

Hot-reloading configuration settings without terminating active streaming client requests is achieved via generation leases managed by `ProviderRuntimeManager` [src/free_claude_code/runtime/provider_manager.py:93-122]().

1. **Generation Boundaries**: Every configuration reload instantiates a new `_ProviderGeneration` [src/free_claude_code/runtime/provider_manager.py:40-49]().
2. **Lease Acquisition**: Incoming HTTP request handlers acquire an active lease on the current generation [src/free_claude_code/runtime/provider_manager.py:129-135]().
3. **Retirement & Draining**: When settings change, the active generation transitions to retired status. New inbound requests immediately bind to the new generation, while existing streaming requests continue execution on the retired generation [src/free_claude_code/runtime/provider_manager.py:228-251]().
4. **Final Closure**: A retired generation’s cleanup task [src/free_claude_code/runtime/provider_manager.py:288-306]() executes only when its `active_leases` counter drops to zero.

**Title: Provider Hot-Reload and Generation Lease Data Flow**
```mermaid
graph LR
    subgraph "Inbound Request"
        Req["Incoming HTTP Request"]
    end

    subgraph "ProviderRuntimeManager"
        Acquire["acquire_lease()"]
        CurrentGen["Current Generation (v2)"]
        RetiredGen["Retired Generation (v1)"]
    end

    subgraph "Cleanup & Disposal"
        ZeroLeases["active_leases == 0"]
        CloseGen["_close_generation()"]
    end

    Req --> Acquire
    Acquire -- "Active Requests" --> CurrentGen
    RetiredGen -- "In-flight Streams" --> ZeroLeases
    ZeroLeases --> CloseGen
```
Sources: [src/free_claude_code/runtime/provider_manager.py:40-135](), [src/free_claude_code/runtime/provider_manager.py:228-306]()

---

## Dependency Injection System

FastAPI dependencies decouple HTTP endpoints from application logic and manage state boundaries:

- **`get_services`**: Pulls the `ApiServices` container from `request.app.state.services` [tests/api/test_dependencies.py:53-61]().
- **`resolve_provider`**: Uses a `RequestRuntimeLease` to fetch the designated provider instance, caching initialization state across requests [tests/api/test_dependencies.py:75-95]().
- **`require_proxy_auth`**: Enforces strict `Bearer` token validation when `proxy_auth_enabled` is active, rejecting legacy or malformed authorization headers [tests/api/test_dependencies.py:125-216]().

Sources: [tests/api/test_dependencies.py:53-216]()

---

## Exception Handling & Wire-Protocol Mapping

Global exception handlers registered in `create_app` map internal exceptions into wire-protocol compliant payloads (`anthropic`, `openai`, `gemini`) [src/free_claude_code/api/app.py:64-190]().

| Exception Type | Handler Behavior | Source Code Reference |
| :--- | :--- | :--- |
| `HTTPException` | Evaluates request route via `generation_api()` to return formatted error JSON (OpenAI, Gemini, or default Starlette handler). | [src/free_claude_code/api/app.py:64-84]() |
| `CodeError` | Maps code session errors (`CodeNotFoundError`, `CodeValidationError`, etc.) to HTTP status codes (404, 400, 409, 503) with disabled caching headers. | [src/free_claude_code/api/app.py:85-103]() |
| `RequestValidationError` | Summarizes validation failure bodies without exposing secret data, emitting structured trace events and protocol-specific 400/422 responses. | [src/free_claude_code/api/app.py:104-152]() |
| `ApplicationError` | Formats defensive application faults into the wire protocol expected by the client (`/v1/messages`, `/v1/responses`, etc.). | [src/free_claude_code/api/app.py:153-161]() |
| `Exception` (General) | Returns a correlated 500 `api_error` payload, optionally logging redacted tracebacks if `log_api_error_tracebacks` is enabled. | [src/free_claude_code/api/app.py:162-190](), [tests/api/test_app_lifespan_and_errors.py:136-170]() |

Sources: [src/free_claude_code/api/app.py:64-190](), [tests/api/test_app_lifespan_and_errors.py:100-170]()

---

## Server Supervisor & Uvicorn Integration

Production runtime execution is managed by `ServerSupervisor` in `src/free_claude_code/cli/commands.py` [src/free_claude_code/cli/commands.py:133-164]() working in conjunction with `RuntimeServer` [src/free_claude_code/cli/uvicorn_server.py]().

- **Lifecycle Supervision**: `ServerSupervisor` tracks observable states (`STARTING`, `RUNNING`, `STOPPING`, `STOPPED`) and coordinates process-level restarts triggered by configuration updates or Admin UI actions [src/free_claude_code/cli/commands.py:124-164]().
- **Port Collision Handling**: If port binding fails with `EADDRINUSE`, `_log_port_in_use` queries the existing listener to determine whether another `free-claude-code` instance or an unrelated application occupies the port, providing actionable diagnostic warnings [src/free_claude_code/cli/commands.py:83-122]().
- **Graceful Shutdown**: Integrates with socket reservation pools (`ServerSockets`) and event-feed connection draining to guarantee zero packet loss during restarts [tests/cli/test_server_shutdown.py:18-133]().

**Title: Server Supervisor and Uvicorn Runtime Integration**
```mermaid
graph TD
    CliEntry["fcc-server / commands.serve()"] --> Supervisor["ServerSupervisor.run()"]
    Supervisor --> Lock["InterprocessFileLock(server_owner_lock_path)"]
    Lock --> UvicornServer["RuntimeServer (Uvicorn)"]
    UvicornServer --> Sockets["ServerSockets.reserve()"]
    Sockets --> ASGIApp["RuntimeASGIApp"]
    ASGIApp --> AppRuntime["ApplicationRuntime"]
```
Sources: [src/free_claude_code/cli/commands.py:71-197](), [tests/cli/test_server_shutdown.py:18-133]()

---

# Page: API Routes & Request Handling

# API Routes & Request Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/free_claude_code/api/generation_paths.py](src/free_claude_code/api/generation_paths.py)
- [src/free_claude_code/api/handlers/token_count.py](src/free_claude_code/api/handlers/token_count.py)
- [src/free_claude_code/api/inline_system_turns.py](src/free_claude_code/api/inline_system_turns.py)
- [src/free_claude_code/api/request_errors.py](src/free_claude_code/api/request_errors.py)
- [src/free_claude_code/api/request_ids.py](src/free_claude_code/api/request_ids.py)
- [src/free_claude_code/api/request_lifetime.py](src/free_claude_code/api/request_lifetime.py)
- [src/free_claude_code/api/routes.py](src/free_claude_code/api/routes.py)
- [src/free_claude_code/application/errors.py](src/free_claude_code/application/errors.py)
- [src/free_claude_code/application/web_tools/service.py](src/free_claude_code/application/web_tools/service.py)
- [src/free_claude_code/core/anthropic/errors.py](src/free_claude_code/core/anthropic/errors.py)
- [tests/api/test_api.py](tests/api/test_api.py)
- [tests/api/test_auth.py](tests/api/test_auth.py)
- [tests/api/test_cooldown_cleanup.py](tests/api/test_cooldown_cleanup.py)
- [tests/api/test_execution_failure_contract.py](tests/api/test_execution_failure_contract.py)
- [tests/api/test_four_protocol_matrix.py](tests/api/test_four_protocol_matrix.py)
- [tests/api/test_gemini_ingress.py](tests/api/test_gemini_ingress.py)
- [tests/api/test_native_anthropic.py](tests/api/test_native_anthropic.py)
- [tests/api/test_request_lifetime.py](tests/api/test_request_lifetime.py)
- [tests/core/anthropic/test_errors.py](tests/core/anthropic/test_errors.py)
- [tests/providers/test_openai_chat_transport.py](tests/providers/test_openai_chat_transport.py)

</details>



This page details the FastAPI route implementations, request validation logic, inline system turn checks, authentication middleware, generation path classification, token counting utilities, error-to-HTTP mapping, and response stream construction. The API layer acts as the primary ingress surface for harnesses like Claude Code, Codex, Pi, and Muse, translating incoming payloads across four distinct wire protocols (Anthropic Messages, OpenAI Chat Completions, OpenAI Responses, and Gemini native) into internal application requests managed by generation leases.

## Purpose & Scope

The API package (`src/free_claude_code/api/`) exposes a unified HTTP and ASGI surface. Its responsibilities include:
* Declaring REST route handlers in `[src/free_claude_code/api/routes.py]()`.
* Enforcing authentication policies via FastAPI dependencies in `[src/free_claude_code/api/dependencies.py]()`.
* Validating incoming request models and intercepting invalid inline system turns via `[src/free_claude_code/api/inline_system_turns.py]()`.
* Dispatching traffic to protocol-specific handlers (`MessagesHandler`, `ResponsesHandler`, `ChatHandler`, `GeminiHandler`) located in `[src/free_claude_code/api/handlers/]()`.
* Mapping internal `ExecutionFailure` objects to protocol-compliant HTTP error payloads in `[src/free_claude_code/api/request_errors.py]()`.
* Managing client request lifetimes and stream cleanup hooks via `[src/free_claude_code/api/response_streams.py]()` and `[src/free_claude_code/api/request_lifetime.py]()`.

Sources: `[src/free_claude_code/api/routes.py:1-60]`, `[src/free_claude_code/api/dependencies.py:1-45]`, `[src/free_claude_code/api/request_errors.py:1-40]()`

## Route Surface & Endpoints

The proxy exposes standard agent ingress endpoints alongside diagnostic and control routes.

| Method | Endpoint | Description | Handler / Implementation |
| :--- | :--- | :--- | :--- |
| `POST` | `/v1/messages` | Primary Anthropic-compatible chat completions. | `_create_messages_response` / `MessagesHandler` `[src/free_claude_code/api/routes.py:170-185]()` |
| `POST` | `/v1/messages/count_tokens` | Anthropic token estimation. | `TokenCountHandler` `[src/free_claude_code/api/handlers/token_count.py]()` |
| `POST` | `/v1/responses` | OpenAI Responses API projection (Muse agent). | `ResponsesHandler` `[src/free_claude_code/api/handlers/responses.py]()` |
| `POST` | `/v1/chat/completions` | OpenAI Chat Completions API. | `ChatHandler` `[src/free_claude_code/api/handlers/chat.py]()` |
| `POST` | `/v1beta/models/{resource:path}` | Gemini native generation (`generateContent` / `streamGenerateContent`). | `create_gemini_response` / `GeminiHandler` `[src/free_claude_code/api/routes.py:69-131]()` |
| `POST` | `/v1/models/{resource:path}` | Alternative Gemini ingress for customized base URLs. | `create_gemini_response` `[src/free_claude_code/api/routes.py:69-131]()` |
| `GET` | `/v1/models` | Lists advertised model IDs. | `build_models_list_response` `[src/free_claude_code/api/model_catalog.py]()` |
| `GET` | `/muse-code/models` | Lists direct Responses models for Muse Code. | `build_muse_models_list_response` `[src/free_claude_code/api/model_catalog.py]()` |
| `GET` | `/health` | Simple health status check. | Inline route `[tests/api/test_api.py:144-149]()` |
| `GET` | `/stop` | Terminates the local proxy runtime. | Admin runtime shutdown hook |
| `GET` | `/` | Returns current proxy configuration and status. | Inline route `[tests/api/test_api.py:137-142]()` |

Incoming request paths are classified via `generation_api(path)` to determine which wire protocol handler applies `[src/free_claude_code/api/generation_paths.py:10-23]()`.

Sources: `[src/free_claude_code/api/routes.py:69-145]`, `[src/free_claude_code/api/generation_paths.py:1-23]`, `[tests/api/test_api.py:137-162]()`

## Request Validation & Inline System Turns

Before processing message payloads, incoming requests undergo strict validation:
* **Non-empty messages**: `require_non_empty_messages()` ensures that `messages` sequences contain at least one turn `[src/free_claude_code/api/request_errors.py:33-35]()`.
* **Inline System Turn Interception**: `reject_inline_system_turns()` inspects request bodies for `system` roles embedded within the `messages` list. Because standard Anthropic APIs require system instructions in a top-level field, embedding them in `messages` triggers an `InvalidRequestError` with error code `mid_conversation_system_not_supported` `[src/free_claude_code/api/inline_system_turns.py:13-41]()`. Claude Code clients recognize this error code and automatically retry without inline system turns.

Sources: `[src/free_claude_code/api/request_errors.py:33-35]`, `[src/free_claude_code/api/inline_system_turns.py:1-41]()`

## Authentication Middleware

The proxy implements role-based authentication dependencies depending on the target protocol:
1. **Anthropic Proxy Auth (`require_anthropic_proxy_auth`)**: Applied to `/v1/messages` and `/v1/messages/count_tokens`. It accepts credentials via `X-API-Key`, `Authorization: Bearer`, or `anthropic-auth-token` headers, giving `Authorization` precedence over legacy API keys `[src/free_claude_code/api/dependencies.py:37]`, `[tests/api/test_auth.py:80-116]()`.
2. **Gemini Proxy Auth (`require_gemini_proxy_auth`)**: Applied to Gemini ingress routes (`/v1beta/models/...`), validating proxy credentials supplied via headers, query parameters (`?key=...`), or bearer tokens before stripping them so upstream providers receive clean requests `[src/free_claude_code/api/dependencies.py:38]`, `[tests/api/test_gemini_ingress.py:125-153]()`.
3. **General Proxy Auth (`require_proxy_auth`)**: Applied to chat completions, responses, and admin endpoints `[src/free_claude_code/api/dependencies.py:39]()`.

Sources: `[src/free_claude_code/api/dependencies.py:34-41]`, `[tests/api/test_auth.py:12-116]`, `[tests/api/test_gemini_ingress.py:125-153]()`

## Generation Paths & Handler Architecture

When an agent invokes a generation endpoint, the FastAPI route acquires a `RequestRuntimeLease` from `ApiServices.requests`, waits for token estimation to settle, and instantiates the appropriate handler.

Title: Request Ingress & Handler Dispatch Flow (Natural Language to Code Entity Space)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace [Incoming Client Request]"
        NL1["Claude Code CLI"] --> |"POST /v1/messages"| R1["router.py"]
        NL2["Muse Agent"] --> |"POST /v1/responses"| R1
        NL3["OpenAI Harness"] --> |"POST /v1/chat/completions"| R1
        NL4["Gemini SDK"] --> |"POST /v1beta/models/...:generateContent"| R1
    end

    subgraph "CodeEntitySpace [API Dispatch & Handlers]"
        R1 --> D["ApiServices.requests.acquire()"]
        D --> H1["MessagesHandler (api/handlers/messages.py)"]
        D --> H2["ResponsesHandler (api/handlers/responses.py)"]
        D --> H3["ChatHandler (api/handlers/chat.py)"]
        D --> H4["GeminiHandler (api/handlers/gemini.py)"]
        H1 --> P["ProviderExecutor / ModelRouter"]
        H2 --> P
        H3 --> P
        H4 --> P
    end

    style NL1 stroke-width:2px
    style H1 stroke-width:2px
    style P stroke-width:2px
```
Sources: `[src/free_claude_code/api/routes.py:69-163]`, `[src/free_claude_code/api/handlers/messages.py]`, `[src/free_claude_code/api/handlers/responses.py]`, `[src/free_claude_code/api/handlers/chat.py]`, `[src/free_claude_code/api/handlers/gemini.py]()`

## Response Stream Construction & Lifetime Binding

Streaming endpoints wrap underlying async provider generators in Server-Sent Events (SSE) streams and bind their cleanup to `RequestRuntimeLease.release`.
* **Lifetime Binding**: `bind_response_lifetime()` ensures that whether a stream completes successfully, raises an exception, or is disconnected by the client, the execution lease and runtime tokens are properly released `[src/free_claude_code/api/response_streams.py:55]`.
* **Client Disconnect Handling**: `ClientRequestLifetimeMiddleware` tracks client connection states at the pure-ASGI boundary, propagating cancellation signals downstream to prevent orphan provider requests `[src/free_claude_code/api/request_lifetime.py:13-14]`.

Sources: `[src/free_claude_code/api/response_streams.py:55]`, `[src/free_claude_code/api/request_lifetime.py:1-135]()`

## Error-to-HTTP Mapping & Fault Propagation

When upstream providers or internal checks fail, the API layer translates neutral `ExecutionFailure` objects into wire-compliant JSON error envelopes or SSE error frames.

Title: Error Transformation Mapping (Natural Language to Code Entity Space)
```mermaid
graph LR
    subgraph "CodeEntitySpace [Internal Exception Model]"
        EF["ExecutionFailure(kind=RATE_LIMIT, status_code=429)"]
        AE["ApplicationError"]
    end

    subgraph "CodeEntitySpace [Mapping Functions]"
        EF --> M1["anthropic_failure_payload()"]
        EF --> M2["openai_error_payload()"]
        EF --> M3["gemini_error_payload()"]
        AE --> M4["ordinary_application_error_response()"]
    end

    subgraph "NaturalLanguageSpace [Wire Protocol Responses]"
        M1 --> W1["Anthropic 429 rate_limit_error"]
        M2 --> W2["OpenAI 429 rate_limit_exceeded"]
        M3 --> W3["Gemini 429 RESOURCE_EXHAUSTED"]
        M4 --> W4_Err["Protocol-Specific HTTP JSON"]
    end

    style EF stroke-width:2px
    style W1 stroke-width:2px
    style W2 stroke-width:2px
```
Sources: `[src/free_claude_code/api/request_errors.py:38-67]`, `[src/free_claude_code/core/anthropic/errors.py:74-84]`, `[src/free_claude_code/core/openai_responses/errors.py]`, `[src/free_claude_code/core/gemini/errors.py]()`

* **Error Payloads**: `anthropic_failure_payload()` formats errors with `type: "error"`, nested error categories, request IDs, and optional error details (`error_code`) `[src/free_claude_code/core/anthropic/errors.py:74-84]()`.
* **Headers**: Error responses include `request-id` headers and `x-should-retry: false` flags for terminal failures to guide client retry logic `[tests/api/test_api.py:111-118]()`.

Sources: `[src/free_claude_code/api/request_errors.py:38-67]`, `[src/free_claude_code/core/anthropic/errors.py:74-124]`, `[tests/api/test_api.py:111-118]()`

---

# Page: Request Optimization (Fast-Path Handlers)

# Request Optimization (Fast-Path Handlers)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/free_claude_code/api/detection.py](src/free_claude_code/api/detection.py)
- [src/free_claude_code/api/inline_system_turns.py](src/free_claude_code/api/inline_system_turns.py)
- [src/free_claude_code/api/request_errors.py](src/free_claude_code/api/request_errors.py)
- [src/free_claude_code/application/errors.py](src/free_claude_code/application/errors.py)
- [src/free_claude_code/core/anthropic/conversion.py](src/free_claude_code/core/anthropic/conversion.py)
- [src/free_claude_code/core/anthropic/errors.py](src/free_claude_code/core/anthropic/errors.py)
- [src/free_claude_code/core/anthropic/models.py](src/free_claude_code/core/anthropic/models.py)
- [src/free_claude_code/core/anthropic/native.py](src/free_claude_code/core/anthropic/native.py)
- [tests/api/test_api.py](tests/api/test_api.py)
- [tests/api/test_detection.py](tests/api/test_detection.py)
- [tests/api/test_request_utils.py](tests/api/test_request_utils.py)
- [tests/core/anthropic/test_errors.py](tests/core/anthropic/test_errors.py)
- [tests/core/anthropic/test_models.py](tests/core/anthropic/test_models.py)
- [tests/core/anthropic/test_native_messages.py](tests/core/anthropic/test_native_messages.py)
- [tests/providers/test_converter.py](tests/providers/test_converter.py)

</details>



The Request Optimization layer is a high-performance interception mechanism designed to bypass expensive LLM provider calls for predictable, structural, or trivial requests generated by the Claude Code CLI. By identifying specific request patterns, the system can return immediate, locally-computed `MessagesResponse` objects or intercept malformed protocol requests like inline system turns before they hit provider routers.

Sources: [src/free_claude_code/api/optimization_handlers.py:1-155](), [src/free_claude_code/api/inline_system_turns.py:1-41]()

## Overview of Optimization Logic

The optimization logic resides between the FastAPI route handlers and the provider abstraction layer. When a request hits the `/v1/messages` endpoint, it is evaluated by validation guards, including inline system turn rejections in `src/free_claude_code/api/inline_system_turns.py`, and passed through `try_optimizations` in `src/free_claude_code/api/optimization_handlers.py`. This function iterates through a sequence of fast-path handlers, evaluating the `MessagesRequest` against known heuristics defined in `src/free_claude_code/api/detection.py`. If a match is found and the corresponding feature is enabled in `Settings`, a pre-constructed response is returned immediately.

**Diagram: Request Interception and Fast-Path Pipeline**
```mermaid
graph TD
    subgraph "API_Request_Flow"
        A["POST /v1/messages"] --> B["reject_inline_system_turns(body, headers)"]
        B --> C["try_optimizations(request_data, settings)"]
        C --> D{"Any Handler Matches?"}
        D -- "Yes" --> E["Return MessagesResponse (Fast-Path)"]
        D -- "No" --> F["Proceed to Provider Layer"]
    end

    subgraph "api/optimization_handlers.py"
        C --> OH["OPTIMIZATION_HANDLERS"]
        OH --> H1["try_quota_mock"]
        H1 -- "None" --> H2["try_prefix_detection"]
        H2 -- "None" --> H3["try_title_skip"]
        H3 -- "None" --> H4["try_suggestion_skip"]
        H4 -- "None" --> H5["try_filepath_mock"]
    end
```
Sources: [src/free_claude_code/api/optimization_handlers.py:137-155](), [src/free_claude_code/api/inline_system_turns.py:13-41]()

## Detection Heuristics & Code Mapping

The detection layer bridges the "Natural Language Space" (LLM prompts and instruction text) to the "Code Entity Space" (deterministic helper functions in `src/free_claude_code/api/detection.py`).

| Optimization | Natural Language Indicator | Code Entity / Function | Purpose |
|:---|:---|:---|:---|
| **Quota Probe** | `max_tokens == 1` and content contains "quota" | `is_quota_check_request()` | Prevents provider calls for CLI startup health checks. |
| **Title Generation** | System prompt contains "sentence-case title" or JSON "title" fields | `is_title_generation_request()` | Skips the overhead of generating a conversation title. |
| **Prefix Detection** | Message contains `<policy_spec>` and `Command:` | `is_prefix_detection_request()` | Identifies shell command prefixes locally. |
| **Suggestion Mode** | Message contains `[SUGGESTION MODE:` | `is_suggestion_mode_request()` | Bypasses LLM calls for type-ahead autocomplete suggestions. |
| **Filepath Extraction** | System prompt contains "extract any file paths" + `Command:`/`Output:` | `is_filepath_extraction_request()` | Locally parses file paths from shell output. |
| **Safety Stop Sequence** | Transcript format with classification instructions | `detect_safety_classifier_stop_sequence()` | Returns `</severity>` or `</block>` stop hints for safety monitors. |

**Diagram: Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        P1["'quota' + max_tokens=1"]
        P2["'sentence-case title'"]
        P3["'Command:' + policy_spec"]
        P4["'[SUGGESTION MODE:]'"]
        P5["'Output <severity>N</severity>'"]
    end

    subgraph "Code_Entity_Space"
        F1["is_quota_check_request()"]
        F2["is_title_generation_request()"]
        F3["is_prefix_detection_request()"]
        F4["is_suggestion_mode_request()"]
        F5["detect_safety_classifier_stop_sequence()"]
    end

    subgraph "Handlers_And_Responses"
        R1["try_quota_mock()"]
        R2["try_title_skip()"]
        R3["try_prefix_detection()"]
        R4["try_suggestion_skip()"]
        R5["Safety Stop Hint Injection"]
    end

    P1 --> F1 --> R1
    P2 --> F2 --> R2
    P3 --> F3 --> R3
    P4 --> F4 --> R4
    P5 --> F5 --> R5
```
Sources: [src/free_claude_code/api/detection.py:1-34](), [src/free_claude_code/api/optimization_handlers.py:41-134]()

## Inline System Turns Handling

When client harnesses incorrectly place system-role messages inside the `messages` array instead of the top-level `system` property, `reject_inline_system_turns` intercepts the payload.

- **Implementation**: Defined in `src/free_claude_code/api/inline_system_turns.py:13-41` (`reject_inline_system_turns`).
- **Behavior**: Inspects request bodies for messages with `role == "system"`. If detected, it checks the `user-agent` header against `_CLAUDE_CODE_VERSION` regex patterns [src/free_claude_code/api/inline_system_turns.py:8-35](). Modern Claude Code versions recognize the `MID_CONVERSATION_SYSTEM_NOT_SUPPORTED` error code (`mid_conversation_system_not_supported`) to automatically retry without inline system turns; older versions receive an actionable instruction to run `claude update`.

Sources: [src/free_claude_code/api/inline_system_turns.py:1-41]()

## Specific Handler Implementation Details

### Prefix Detection
When the CLI determines the primary command of a shell string (e.g., extracting `git` from `git commit`), `try_prefix_detection` invokes `extract_command_prefix` [src/free_claude_code/api/optimization_handlers.py:41-58](). This utility uses `shlex` to safely parse command strings, handling environment variable prefixes and potential command injection vectors [src/free_claude_code/api/command_utils.py:6-61]().

Sources: [src/free_claude_code/api/optimization_handlers.py:41-58](), [src/free_claude_code/api/command_utils.py:6-61]()

### Filepath Extraction Mock
Claude Code prompts the model to extract file paths from command execution outputs (`ls`, `cat`, `grep`).
1. **Detection**: `is_filepath_extraction_request` inspects `Command:` and `Output:` markers and system instructions [src/free_claude_code/api/detection.py:34]().
2. **Extraction**: `extract_filepaths_from_command` classifies commands into listing commands (returning empty blocks), reading commands (extracting positional arguments), and search utilities (`grep`) that skip flags like `-e` or `-A` to isolate file targets [src/free_claude_code/api/command_utils.py:74-134]().

Sources: [src/free_claude_code/api/detection.py:34](), [src/free_claude_code/api/command_utils.py:74-134]()

### Mocked Response Structure
Handlers utilize the internal `_text_response` helper to return a `MessagesResponse` with hardcoded usage statistics, satisfying client validation:
- **Title Skip**: Returns `"Conversation"` with fixed usage (100 input, 5 output tokens) [src/free_claude_code/api/optimization_handlers.py:89-94]().
- **Suggestion Skip**: Returns an empty string with minimal usage (100 input, 1 output token) [src/free_claude_code/api/optimization_handlers.py:108-112]().
- **Quota Mock**: Returns `"Quota check passed."` [src/free_claude_code/api/optimization_handlers.py:71-76]().

Sources: [src/free_claude_code/api/optimization_handlers.py:25-38](), [src/free_claude_code/api/optimization_handlers.py:71-112]()

## Configuration & Safety Controls

Fast-path optimizations are governed by settings properties in `Settings`:
- `fast_prefix_detection`
- `enable_network_probe_mock`
- `enable_title_generation_skip`
- `enable_suggestion_mode_skip`
- `enable_filepath_extraction_mock`

If any handler encounters an unrecognized payload shape or if its corresponding configuration toggle is disabled, it returns `None`, allowing the request to proceed downstream to the model routing and provider execution layers.

Sources: [src/free_claude_code/api/optimization_handlers.py:45-50](), [src/free_claude_code/api/optimization_handlers.py:149-154](), [src/free_claude_code/config/settings.py:1-50]()

---

# Page: Application Layer & Model Routing

# Application Layer & Model Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/free_claude_code/api/handlers/messages.py](src/free_claude_code/api/handlers/messages.py)
- [src/free_claude_code/api/handlers/responses.py](src/free_claude_code/api/handlers/responses.py)
- [src/free_claude_code/application/execution.py](src/free_claude_code/application/execution.py)
- [src/free_claude_code/application/ports.py](src/free_claude_code/application/ports.py)
- [src/free_claude_code/application/reasoning.py](src/free_claude_code/application/reasoning.py)
- [src/free_claude_code/application/routing.py](src/free_claude_code/application/routing.py)
- [src/free_claude_code/config/env_migrations.py](src/free_claude_code/config/env_migrations.py)
- [src/free_claude_code/config/model_refs.py](src/free_claude_code/config/model_refs.py)
- [src/free_claude_code/providers/base.py](src/free_claude_code/providers/base.py)
- [tests/api/test_api_handlers.py](tests/api/test_api_handlers.py)
- [tests/api/test_classifier_provider_compatibility.py](tests/api/test_classifier_provider_compatibility.py)
- [tests/api/test_model_fallback_wire_controls.py](tests/api/test_model_fallback_wire_controls.py)
- [tests/api/test_openai_responses.py](tests/api/test_openai_responses.py)
- [tests/api/test_safe_logging.py](tests/api/test_safe_logging.py)
- [tests/api/test_web_server_tools.py](tests/api/test_web_server_tools.py)
- [tests/application/test_execution.py](tests/application/test_execution.py)
- [tests/application/test_routing.py](tests/application/test_routing.py)
- [tests/config/test_env_migrations.py](tests/config/test_env_migrations.py)

</details>



The application layer serves as the dependency-leaf boundary in the Free Claude Code architecture. It orchestrates inbound API requests across multiple protocols, maps abstract model tiers (`fable`, `opus`, `sonnet`, `haiku`) to concrete provider implementations via the `ModelRouter`, and governs the execution lifecycle including token counting, reasoning policies, and fallback handling.

For deep technical details on decision logic, runner traces, and midstream commit barriers, see [Model Fallback & Commit Barriers](#2.4.1).

---

## Provider Execution & Orchestration

The `ProviderExecutor` is the central orchestrator for executing inference requests across adapters. It bridges incoming API requests and backend providers by computing input tokens, resolving provider instances, and managing attempt loops [src/free_claude_code/application/execution.py:52-73]().

### Key Responsibilities
- **Token Counting**: Calculates input tokens for Anthropic Messages, OpenAI Responses, and Gemini protocols using dedicated protocol counters [src/free_claude_code/core/anthropic/tokens.py:1-30](), [src/free_claude_code/core/openai_responses:1-25]().
- **Request Wrapping**: Prepares routed payloads and forwards headers (`request_headers`) and model metadata to providers [src/free_claude_code/application/execution.py:52-73]().
- **Stream Composition**: Intercepts stream outputs, manages recovery states via `ContinuationSeed`, and traces event progression [src/free_claude_code/application/execution.py:20-30]().

**Diagram: Inference Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        ClientReq["UserInferenceRequest claude-3-5-sonnet"] --> ApiHandler["MessagesHandler.create"]
    end

    subgraph "Code Entity Space"
        ApiHandler --> Router["ModelRouter.resolve_messages_request"]
        Router --> RoutedReq["RoutedMessagesRequest"]
        RoutedReq --> Exec["ProviderExecutor.stream_messages"]
        Exec --> Resolver["ProviderResolver"]
        Resolver --> Port["BaseProvider.stream_messages"]
    end
```
Sources: [src/free_claude_code/application/execution.py:52-135](), [src/free_claude_code/api/handlers/messages.py:119-145]()

---

## Model Routing & Tier Mapping

The `ModelRouter` translates incoming model names or family aliases into resolved routes (`ResolvedModelRoute`), pairing a primary `ProviderModelTarget` with an ordered tuple of fallback candidates [src/free_claude_code/application/routing.py:125-172]().

### Model Ref & Tier Resolution
Model references adhere to the `provider_id/model_name` syntax [src/free_claude_code/config/model_refs.py:1-30](). The router checks direct provider matches first, falling back to tier configurations (`MODEL_OPUS`, `MODEL_SONNET`, etc.) when alias strings are encountered [src/free_claude_code/application/routing.py:131-172]().

**Diagram: Model Routing Logic**
```mermaid
graph LR
    subgraph "Natural Language Space"
        RawModel["ModelAlias claude-3-opus"] --> TierConfig["ModelTierMapping"]
    end

    subgraph "Code Entity Space"
        TierConfig --> Router["ModelRouter.resolve"]
        Router --> Resolved["ResolvedModelRoute"]
        Resolved --> Primary["ProviderModelTarget primary"]
        Resolved --> Fallbacks["tuple ProviderModelCandidate fallbacks"]
    end
```
Sources: [src/free_claude_code/application/routing.py:125-172](), [src/free_claude_code/config/model_refs.py:1-40]()

---

## Core Application Components & Ports

The application layer defines strict interfaces (`ports.py`) and domain policies to keep core logic decoupled from concrete transports.

- **`ReasoningPolicy`**: Controls extended reasoning ("thinking" modes), reasoning effort levels, and replay behavior across providers [src/free_claude_code/core/reasoning.py:1-35]().
- **`ProviderPort` / `ProviderResolver`**: Protocols defining how provider instances are resolved and invoked without importing concrete provider modules directly [src/free_claude_code/application/ports.py:1-50]().
- **`WebToolService`**: Integrates server-side web search and fetch capabilities directly into the application loop when enabled [src/free_claude_code/application/web_tools/service.py:1-40]().
- **Application Errors**: Domain exceptions like `InvalidRequestError`, `UnknownProviderError`, and `ApplicationError` map cleanly to wire protocol errors [src/free_claude_code/application/errors.py:1-30]().

| Component | File Path | Role |
| :--- | :--- | :--- |
| `ProviderExecutor` | `application/execution.py` | Orchestrates token counting, request setup, and fallback execution. |
| `ModelRouter` | `application/routing.py` | Resolves model strings and tiers to concrete provider targets. |
| `ProviderResolver` | `application/ports.py` | Callable protocol type for resolving provider instances by ID and key index. |
| `ReasoningPolicy` | `core/reasoning.py` | Governs thinking budgets and client reasoning preferences. |
| `WebToolService` | `application/web_tools/service.py` | Executes server-side web search and fetch operations. |

Sources: [src/free_claude_code/application/execution.py:52-73](), [src/free_claude_code/application/routing.py:125-172](), [src/free_claude_code/application/ports.py:1-50](), [src/free_claude_code/application/errors.py:1-30]()

---

## Child Pages

- [Model Fallback & Commit Barriers](#2.4.1) — Detailed coverage of the `model_fallback` package: decision logic, execution runner, traces, commit-barrier semantics, hidden stream retries, and midstream fallback behavior.

---

# Page: Model Fallback & Commit Barriers

# Model Fallback & Commit Barriers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/free_claude_code/application/model_fallback/__init__.py](src/free_claude_code/application/model_fallback/__init__.py)
- [src/free_claude_code/application/model_fallback/decision.py](src/free_claude_code/application/model_fallback/decision.py)
- [src/free_claude_code/application/model_fallback/runner.py](src/free_claude_code/application/model_fallback/runner.py)
- [src/free_claude_code/application/model_fallback/traces.py](src/free_claude_code/application/model_fallback/traces.py)
- [src/free_claude_code/application/model_fallback/types.py](src/free_claude_code/application/model_fallback/types.py)
- [src/free_claude_code/providers/recovery_policy/__init__.py](src/free_claude_code/providers/recovery_policy/__init__.py)
- [src/free_claude_code/providers/recovery_policy/decision.py](src/free_claude_code/providers/recovery_policy/decision.py)
- [src/free_claude_code/providers/recovery_policy/timing.py](src/free_claude_code/providers/recovery_policy/timing.py)
- [tests/api/test_hidden_stream_retries.py](tests/api/test_hidden_stream_retries.py)
- [tests/api/test_midstream_model_fallback.py](tests/api/test_midstream_model_fallback.py)
- [tests/application/test_model_candidate_execution.py](tests/application/test_model_candidate_execution.py)
- [tests/application/test_model_fallback_decision.py](tests/application/test_model_fallback_decision.py)
- [tests/application/test_model_fallback_decisions.py](tests/application/test_model_fallback_decisions.py)
- [tests/providers/test_lmstudio_prepared_guard.py](tests/providers/test_lmstudio_prepared_guard.py)
- [tests/providers/test_recovery_failure_transitions.py](tests/providers/test_recovery_failure_transitions.py)
- [tests/providers/test_recovery_policy.py](tests/providers/test_recovery_policy.py)

</details>



## Purpose & Scope
This page details the implementation of the `model_fallback` package (`src/free_claude_code/application/model_fallback/`), which manages model resilience through ordered candidate execution, pure fallback decision logic, commit-barrier semantics, hidden stream retries, and midstream fallback continuation behavior.

---

## 1. Fallback Package Architecture & Data Flow
The fallback system orchestrates sequential attempts across a prioritized tuple of `ProviderModelCandidate` targets. When an active model candidate fails mid-stream or during opening, the runner evaluates whether content has been released to the client (the commit barrier), computes a recovery seed, and transitions to the next available provider model.

Diagram 1 bridges the natural language concept of model switching to code entities:

```mermaid
graph TD
    A["IncomingRequest"] --> B["stream_model_candidates"]
    B --> C["open_candidate"]
    C --> D["ProviderStream"]
    D --> E{"Chunk Yielded or Error?"}
    E -->|"Chunk & No Commit"| F["release_content / commit_barrier"]
    E -->|"ExecutionFailure"| G["next_step"]
    G --> H["FallbackStep: Fail / Handoff / Fallback"]
    H -->|"Fallback"| I["ContinuationSeed"]
    I --> B
    
    classDef default stroke:#000,fill:#fff;
```
*Sources: [src/free_claude_code/application/model_fallback/runner.py:20-129](), [src/free_claude_code/application/model_fallback/decision.py:49-85]()*

---

## 2. Decision Logic & State Machine
The core routing and recovery decision engine resides in `decision.py`. The pure function `next_step` evaluates a candidate failure against the delivery state, checking whether content has been released and whether a continuation seed exists.

```mermaid
stateDiagram-v2
    [*] --> EvaluateFailure
    EvaluateFailure --> CheckContext: "CandidateFailure has stream_context"
    CheckContext --> AssessRecovery: "assess_recovery()"
    AssessRecovery --> Fail: "Action is STOP"
    AssessRecovery --> Handoff: "Action is HANDOFF"
    AssessRecovery --> Fallback: "Action is CONTINUE or RESTART"
    EvaluateFailure --> CheckOutput: "No stream_context"
    CheckOutput --> Fail: "Content released & candidate produced output"
    CheckOutput --> Fallback: "Silent continuation / no output"
```
*Sources: [src/free_claude_code/application/model_fallback/decision.py:49-85](), [tests/application/test_model_fallback_decision.py:154-164]()*

The `next_step` function returns one of three discrete step types defined in `decision.py`:
* `Fail()`: Raises the underlying `ExecutionFailure` to the client [src/free_claude_code/application/model_fallback/decision.py:28-29]().
* `Handoff()`: Terminates the response gracefully so the client can act on already-released tool calls [src/free_claude_code/application/model_fallback/decision.py:33-35]().
* `Fallback(seed, action, reason)`: Proceeds to the next candidate model using the provided `ContinuationSeed` and `RecoveryAction` [src/free_claude_code/application/model_fallback/decision.py:38-44]().

*Sources: [src/free_claude_code/application/model_fallback/decision.py:27-46]()*

---

## 3. Midstream Fallback & Continuation Semantics
When a model fails *after* streaming partial text or reasoning blocks, the application must avoid repeating already delivered tokens to the user while maintaining conversational integrity. 

1. **Prefix Capture**: `StreamDeliveryState` tracks the accumulated text and tool state delivered to the client via a bound prefix callback [tests/application/test_model_fallback_decisions.py:90-108]().
2. **Continuation Seeding**: Upon failure, a `ContinuationSeed` is generated containing the delivered message prefix [src/free_claude_code/core/stream_recovery/__init__.py]().
3. **Candidate Handoff**: The subsequent model is opened with the continuation seed injected into its request history, allowing it to seamlessly resume generation where the failed model stopped [tests/api/test_midstream_model_fallback.py:33-61]().

*Sources: [tests/api/test_midstream_model_fallback.py:33-62](), [src/free_claude_code/application/model_fallback/runner.py:111-128]()`

---

## 4. Commit-Barrier & Hidden Stream Retries
To prevent duplicate side-effects (such as executing partial tool calls twice), the package enforces a **commit barrier**. 

* **Pre-Commit Retries**: Before any chunk is successfully yielded to the client (`candidate_committed = False`), an upstream stream failure triggers a transparent, hidden retry of the identical generation or switches candidates without leaking partial output [src/free_claude_code/application/model_fallback/runner.py:45-77]().
* **Post-Commit Lockout**: Once content or a tool call is yielded past the commit barrier, hidden physical retries within the same provider instance are restricted if they violate safety constraints, relying instead on explicit midstream model fallback [tests/api/test_hidden_stream_retries.py:52-68]().

Diagram 2 illustrates the Commit Barrier interaction:

```mermaid
graph TD
    A["Candidate Stream Open"] --> B{"First Chunk Yielded?"}
    B -->|"No"| C["Commit Barrier: Uncommitted (Hidden Retries Allowed)"]
    B -->|"Yes"| D["Commit Barrier: Committed (Public Delivery Active)"]
    C --> E["Failure -> Transparent Physical Retry"]
    D --> F["Failure -> Midstream Fallback / Handoff via next_step"]
    
    classDef default stroke:#000,fill:#fff;
```
*Sources: [src/free_claude_code/application/model_fallback/runner.py:45-77](), [tests/api/test_hidden_stream_retries.py:52-68]()*

---

## 5. Tracing & Observability
The fallback runner emits structured trace events via `loguru` to monitor provider resilience and routing decisions.

* `free_claude_code.model_fallback.started`: Emitted when a candidate fails and a fallback transition is initiated, capturing the failed target, selected target, recovery action, and reason [src/free_claude_code/application/model_fallback/runner.py:118-129]().
* `free_claude_code.model_fallback.selected`: Emitted when a fallback candidate successfully passes the commit barrier and begins yielding chunks [src/free_claude_code/application/model_fallback/runner.py:68-76]().

*Sources: [src/free_claude_code/application/model_fallback/runner.py:68-76](), [src/free_claude_code/application/model_fallback/runner.py:118-129](), [src/free_claude_code/application/model_fallback/traces.py]()`

---

# Page: Web Server Tools

# Web Server Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/free_claude_code/api/handlers/messages.py](src/free_claude_code/api/handlers/messages.py)
- [src/free_claude_code/api/handlers/responses.py](src/free_claude_code/api/handlers/responses.py)
- [src/free_claude_code/api/handlers/token_count.py](src/free_claude_code/api/handlers/token_count.py)
- [src/free_claude_code/application/execution.py](src/free_claude_code/application/execution.py)
- [src/free_claude_code/application/ports.py](src/free_claude_code/application/ports.py)
- [src/free_claude_code/application/web_tools/service.py](src/free_claude_code/application/web_tools/service.py)
- [src/free_claude_code/providers/base.py](src/free_claude_code/providers/base.py)
- [src/free_claude_code/runtime/web_tools/client.py](src/free_claude_code/runtime/web_tools/client.py)
- [tests/api/test_api_handlers.py](tests/api/test_api_handlers.py)
- [tests/api/test_safe_logging.py](tests/api/test_safe_logging.py)
- [tests/api/test_web_server_tools.py](tests/api/test_web_server_tools.py)
- [tests/application/test_execution.py](tests/application/test_execution.py)
- [tests/runtime/test_web_tools_client.py](tests/runtime/test_web_tools_client.py)

</details>



The web server tools subsystem enables Free Claude Code to execute real-time web searches and fetch web page content on the server side. This architecture intercepts specific tool-use requests—either forced by the client or detected via automatic search patterns—and executes local HTTP egress through `WebToolService` and `HTTPWebToolsClient`, bypassing the need for native provider-side tool execution [tests/api/test_web_server_tools.py:12-33]().

## Overview and Configuration

Web server tools are governed by settings in `Settings` that control activation, egress policies, and timeouts [tests/api/test_web_server_tools.py:132-141]().

*   **`enable_web_server_tools`**: A boolean flag determining whether the proxy should advertise and execute `web_search` and `web_fetch` server-side capabilities [tests/api/test_web_server_tools.py:132-134]().
*   **`web_fetch_allow_private_networks`**: A boolean flag controlling whether private/loopback IP ranges are permitted during `web_fetch` egress [tests/api/test_web_server_tools.py:135]().
*   **`web_fetch_allowed_schemes`**: A comma-separated string or frozenset of URI schemes (such as `http` and `https`) permitted for `web_fetch` [tests/api/test_web_server_tools.py:74-76]().

### Data Flow: Web Tool Request Handling

The following diagram bridges natural language/agent requests to the code entities responsible for web server tool execution.

**Natural Language to Code Entities: Web Tool Interception**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Web Search Request"] --> B["Messages API Route"]
        C["Agent Web Fetch Request"] --> B
    end

    subgraph "Code Entity Space"
        B --> D["MessagesHandler.create"]
        D --> E["WebToolService.try_stream_messages"]
        E --> F{"is_web_server_tool_request"}
        F -- "Forced Tool" --> G["HTTPWebToolsClient.search / fetch"]
        F -- "Automatic Search" --> H["plan_automatic_web_search"]
        H --> I["ProviderExecutor.stream_messages"]
    end

    G --> J["StreamOutput SSE Frames"]
    I --> J
```
**Sources:** [src/free_claude_code/api/handlers/messages.py:119-138](), [tests/api/test_web_server_tools.py:27-33]().

## WebToolService & Interception

The `WebToolService` class coordinates incoming requests in `MessagesHandler` to determine whether a request invokes a server-side web tool or requires automatic web search planning [src/free_claude_code/api/handlers/messages.py:85-90]().

*   **`try_stream_messages`**: Inspects the incoming `RoutedMessagesRequest` to check if `enable_web_server_tools` is enabled and if the request contains matching tool definitions or tool calls. If matched, it returns an asynchronous generator yielding `StreamOutput` SSE frames simulating tool use and results [tests/api/test_web_server_tools.py:132-156]().
*   **Automatic Search Planning**: When an agent sends a prompt requesting search capability via hidden or automatic markers (such as `HIDDEN_WEB_SEARCH_NAME`), `plan_automatic_web_search` constructs a plan to let the model generate the search query, which is subsequently executed locally by the runtime client [tests/api/test_web_server_tools.py:27-32]().

**Sources:** [src/free_claude_code/api/handlers/messages.py:85-90](), [tests/api/test_web_server_tools.py:23-33]().

## Runtime Web Tools Client & Egress Policy

Outbound network execution is handled by `HTTPWebToolsClient`, which implements search and fetch operations using `httpx` and `aiohttp` under strict safety rules [src/free_claude_code/runtime/web_tools/client.py:156-203]().

### Egress Policy Enforcement
Before any HTTP fetch operation executes, `enforce_web_fetch_egress` evaluates the target URL against the `WebFetchEgressPolicy` [src/free_claude_code/runtime/web_tools/client.py:181-190](). 
*   **Scheme Validation**: Restricts requests to allowed protocols (`http`, `https`) [tests/api/test_web_server_tools.py:74-76]().
*   **DNS Pinning**: Resolves the target host via `get_validated_stream_addrinfos_for_egress` to inspect IP addresses, blocking private network targets unless `allow_private_network_targets` is explicitly enabled [src/free_claude_code/runtime/web_tools/client.py:188-192](). Violations raise `WebFetchEgressViolation` [tests/api/test_web_server_tools.py:23-26]().

### Resource Ownership and Caps
`HTTPWebToolsClient` ensures request-scoped resource cleanup:
*   **Capped Response Bodies**: Helper functions like `_read_response_body_capped` and `_drain_response_body_capped` ensure that oversized responses do not exhaust memory or violate safety bounds [src/free_claude_code/runtime/web_tools/client.py:35-63]().
*   **Client Isolation**: Each `search` or `fetch` invocation instantiates and closes its underlying HTTP clients and connectors within asynchronous context managers, ensuring proper cancellation propagation [src/free_claude_code/runtime/web_tools/client.py:156-203]().

**Sources:** [src/free_claude_code/runtime/web_tools/client.py:35-203](), [tests/api/test_web_server_tools.py:23-33]().

## Parsers & Streaming Response Construction

To interface with Anthropic-compatible SDK clients, the web tools subsystem converts execution results into Server-Sent Events (SSE).

### Response Construction Architecture
The following diagram details the internal generation of SSE frames for web search and fetch actions.

**Web Tool SSE Generation Architecture**
```mermaid
graph TD
    subgraph "Service & Client"
        A["WebToolService.try_stream_messages"] --> B["HTTPWebToolsClient.search / fetch"]
        B --> C["SearchResultParser / HTMLTextParser"]
    end

    subgraph "Stream Construction"
        C --> D["message_start frame"]
        D --> E["content_block_start tool_use"]
        E --> F["content_block_stop"]
        F --> G["content_block_start tool_result"]
        G --> H["message_delta / message_stop"]
    end

    H --> I["Client SDK Stream Consumption"]
```
**Sources:** [src/free_claude_code/api/handlers/messages.py:132-138](), [src/free_claude_code/runtime/web_tools/client.py:156-179]().

*   **Parsers**: `SearchResultParser` parses HTML search engine responses (such as DuckDuckGo Lite) into structured `WebSearchResult` objects, bounded by `_MAX_SEARCH_RESULTS` [src/free_claude_code/runtime/web_tools/client.py:159-179](). `HTMLTextParser` extracts readable text and page titles from fetched HTML documents [src/free_claude_code/runtime/web_tools/client.py:32]().
*   **Error Safety**: Any execution failures during search or fetch are caught and encapsulated into valid tool result error blocks rather than crashing the overall message request stream, allowing the agent to gracefully handle network or parsing exceptions.

**Sources:** [src/free_claude_code/api/handlers/messages.py:132-138](), [src/free_claude_code/runtime/web_tools/client.py:32-179](), [tests/api/test_web_server_tools.py:132-156]().

---

# Page: Protocol Translation Core (core/)

# Protocol Translation Core (core/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/free_claude_code/api/detection.py](src/free_claude_code/api/detection.py)
- [src/free_claude_code/api/stream_delivery.py](src/free_claude_code/api/stream_delivery.py)
- [src/free_claude_code/core/anthropic/__init__.py](src/free_claude_code/core/anthropic/__init__.py)
- [src/free_claude_code/core/anthropic/content.py](src/free_claude_code/core/anthropic/content.py)
- [src/free_claude_code/core/anthropic/conversion.py](src/free_claude_code/core/anthropic/conversion.py)
- [src/free_claude_code/core/anthropic/models.py](src/free_claude_code/core/anthropic/models.py)
- [src/free_claude_code/core/anthropic/native.py](src/free_claude_code/core/anthropic/native.py)
- [src/free_claude_code/core/anthropic/native_stream.py](src/free_claude_code/core/anthropic/native_stream.py)
- [src/free_claude_code/core/anthropic/sse_aggregation.py](src/free_claude_code/core/anthropic/sse_aggregation.py)
- [src/free_claude_code/core/anthropic/tokens.py](src/free_claude_code/core/anthropic/tokens.py)
- [src/free_claude_code/core/chat_completions/tool_calls.py](src/free_claude_code/core/chat_completions/tool_calls.py)
- [src/free_claude_code/core/continuation_overlap.py](src/free_claude_code/core/continuation_overlap.py)
- [src/free_claude_code/core/continuation_request.py](src/free_claude_code/core/continuation_request.py)
- [src/free_claude_code/core/continuation_stream.py](src/free_claude_code/core/continuation_stream.py)
- [src/free_claude_code/core/delivered_response.py](src/free_claude_code/core/delivered_response.py)
- [src/free_claude_code/core/gemini/native_request.py](src/free_claude_code/core/gemini/native_request.py)
- [src/free_claude_code/core/gemini/response.py](src/free_claude_code/core/gemini/response.py)
- [src/free_claude_code/core/history_replay.py](src/free_claude_code/core/history_replay.py)
- [src/free_claude_code/core/openai_responses/ids.py](src/free_claude_code/core/openai_responses/ids.py)
- [src/free_claude_code/core/openai_responses/messages_stream.py](src/free_claude_code/core/openai_responses/messages_stream.py)
- [src/free_claude_code/core/openai_responses/native.py](src/free_claude_code/core/openai_responses/native.py)
- [src/free_claude_code/core/openai_responses/provider_input.py](src/free_claude_code/core/openai_responses/provider_input.py)
- [src/free_claude_code/core/openai_responses/provider_stream.py](src/free_claude_code/core/openai_responses/provider_stream.py)
- [src/free_claude_code/core/stream_recovery.py](src/free_claude_code/core/stream_recovery.py)
- [src/free_claude_code/core/token_estimation.py](src/free_claude_code/core/token_estimation.py)
- [src/free_claude_code/providers/continuation.py](src/free_claude_code/providers/continuation.py)
- [src/free_claude_code/providers/history_replay.py](src/free_claude_code/providers/history_replay.py)
- [src/free_claude_code/providers/openai_responses/presentation.py](src/free_claude_code/providers/openai_responses/presentation.py)
- [tests/api/test_chat_accounting_wire.py](tests/api/test_chat_accounting_wire.py)
- [tests/api/test_detection.py](tests/api/test_detection.py)
- [tests/api/test_request_utils.py](tests/api/test_request_utils.py)
- [tests/contracts/test_offline_startup.py](tests/contracts/test_offline_startup.py)
- [tests/core/anthropic/test_models.py](tests/core/anthropic/test_models.py)
- [tests/core/anthropic/test_native_messages.py](tests/core/anthropic/test_native_messages.py)
- [tests/core/anthropic/test_native_messages_stream.py](tests/core/anthropic/test_native_messages_stream.py)
- [tests/core/openai_responses/test_native.py](tests/core/openai_responses/test_native.py)
- [tests/core/openai_responses/test_provider_input.py](tests/core/openai_responses/test_provider_input.py)
- [tests/core/openai_responses/test_provider_stream.py](tests/core/openai_responses/test_provider_stream.py)
- [tests/core/openai_responses/test_responses_from_messages_stream.py](tests/core/openai_responses/test_responses_from_messages_stream.py)
- [tests/core/test_chat_accounting_trailers.py](tests/core/test_chat_accounting_trailers.py)
- [tests/core/test_native_gemini_request.py](tests/core/test_native_gemini_request.py)
- [tests/core/test_token_estimation.py](tests/core/test_token_estimation.py)
- [tests/providers/test_chat_translated_transport.py](tests/providers/test_chat_translated_transport.py)
- [tests/providers/test_continuation_request.py](tests/providers/test_continuation_request.py)
- [tests/providers/test_converter.py](tests/providers/test_converter.py)
- [tests/providers/test_gemini_review_regressions.py](tests/providers/test_gemini_review_regressions.py)
- [tests/providers/test_gemini_transport.py](tests/providers/test_gemini_transport.py)
- [tests/providers/test_google_cache_provenance.py](tests/providers/test_google_cache_provenance.py)
- [tests/providers/test_history_corrections.py](tests/providers/test_history_corrections.py)
- [tests/providers/test_history_transports.py](tests/providers/test_history_transports.py)
- [tests/providers/test_native_reasoning_completion.py](tests/providers/test_native_reasoning_completion.py)
- [tests/providers/test_native_tool_arguments.py](tests/providers/test_native_tool_arguments.py)
- [tests/providers/test_openai_chat_stream_output.py](tests/providers/test_openai_chat_stream_output.py)
- [tests/providers/test_reasoning_representation_lifecycle.py](tests/providers/test_reasoning_representation_lifecycle.py)

</details>



## Overview and Scope

The `core/` package provides the protocol translation, data modeling, streaming ledger, token estimation, and history replay infrastructure that powers Free Claude Code. It sits between incoming client protocol endpoints (such as Anthropic Messages API format) and downstream backend provider integrations (OpenAI Chat, OpenAI Responses, Gemini, and custom providers). 

By abstracting protocol differences into clean intermediate representations and stateful stream transformers, `core/` allows the proxy to ingest requests from coding agent harnesses like Claude Code and project them onto heterogeneous upstream provider APIs without data loss.

```mermaid
title "Natural Language to Code Entity Space: Protocol Translation Pipeline"
graph TD
    subgraph "Natural Language Space"
        A["Incoming Agent Request"] --> B["Anthropic Messages Protocol"]
        B --> C["Protocol Translation Core core/"]
        C --> D["Upstream Model Provider"]
    end
    subgraph "Code Entity Space"
        E["MessagesRequest src/free_claude_code/core/anthropic/models.py"] --> F["AnthropicToOpenAIConverter src/free_claude_code/core/anthropic/conversion.py"]
        F --> G["build_responses_provider_request src/free_claude_code/core/openai_responses/provider_input.py"]
        G --> H["ResponsesProviderStream src/free_claude_code/core/openai_responses/provider_stream.py"]
    end
    B -.-> E
    C -.-> F
    C -.-> G
    C -.-> H
```

Sources: `src/free_claude_code/core/anthropic/models.py:1-214]`, `src/free_claude_code/core/anthropic/conversion.py:1-125]`, `src/free_claude_code/core/openai_responses/provider_input.py:41-105]`, `src/free_claude_code/core/openai_responses/provider_stream.py:54-112]()`.

---

## Anthropic Message Models & Protocol Conversion

The `core/anthropic/` submodule defines strict Pydantic models for the Anthropic Messages protocol and conversion routines that map these objects into OpenAI-compatible chats and requests.

### Pydantic Models

Requests and responses are validated using `MessagesRequest`, `TokenCountRequest`, and content block classes (`ContentBlockText`, `ContentBlockToolUse`, `ContentBlockThinking`, etc.) defined in `src/free_claude_code/core/anthropic/models.py`. These models allow extra fields via `_AnthropicBlockBase` to preserve protocol extensions like `cache_control` [src/free_claude_code/core/anthropic/models.py:8-12]().

### Conversion Engine

`AnthropicToOpenAIConverter` in `src/free_claude_code/core/anthropic/conversion.py` handles the transformation of Anthropic messages, system prompts, tool declarations, and tool choices into OpenAI chat completion structures. When content cannot be translated without data loss, an `OpenAIConversionError` is raised [src/free_claude_code/core/anthropic/conversion.py:40-42]().

```mermaid
title "Code Entity Space: Anthropic to OpenAI Conversion Flow"
graph LR
    A["MessagesRequest src/free_claude_code/core/anthropic/models.py"] --> B["AnthropicToOpenAIConverter src/free_claude_code/core/anthropic/conversion.py"]
    B --> C["convert_system_prompt src/free_claude_code/core/anthropic/conversion.py"]
    B --> D["convert_messages src/free_claude_code/core/anthropic/conversion.py"]
    B --> E["convert_tools src/free_claude_code/core/anthropic/conversion.py"]
    C --> F["OpenAI Chat Request Body"]
    D --> F
    E --> F
```

Sources: `src/free_claude_code/core/anthropic/models.py:1-214]`, `src/free_claude_code/core/anthropic/conversion.py:1-125]()`.

---

## SSE Management, Ledger, and Streaming Contracts

To stream responses back to clients in real time while tracking block lifecycles, `core/anthropic/` includes streaming utilities and the `AnthropicStreamLedger`.

### Stream Ledger & Contracts

The stream ledger manages block indexing, text block start/delta/stop markers, and tool call generation across streaming chunks. It ensures well-formed Server-Sent Events (SSE) compliance for the Anthropic protocol.

```mermaid
title "Code Entity Space: Stream Ledger and SSE Building"
graph TD
    A["Upstream Stream Event"] --> B["ResponsesProviderStream src/free_claude_code/core/openai_responses/provider_stream.py"]
    B --> C["AnthropicStreamLedger src/free_claude_code/core/anthropic/streaming.py"]
    C --> D["message_start"]
    C --> E["content_block_start"]
    C --> F["content_block_delta"]
    C --> G["content_block_stop"]
    C --> H["message_delta"]
    C --> I["message_stop"]
```

Sources: `src/free_claude_code/core/anthropic/streaming.py:1-100]`, `src/free_claude_code/core/openai_responses/provider_stream.py:54-112]()`.

---

## OpenAI Responses Core

The `core/openai_responses/` package handles requests and responses conforming to the OpenAI Responses API specification.

### Key Components

- **`provider_input.py`**: Exports `build_responses_provider_request()`, which maps `MessagesRequest` inputs into stateful OpenAI Responses requests containing instructions, structured inputs, tools, and reasoning policies [src/free_claude_code/core/openai_responses/provider_input.py:41-105]().
- **`provider_stream.py`**: Defines `ResponsesProviderStream`, a stateful adapter that translates upstream OpenAI Responses SSE events into Anthropic Messages SSE output via `AnthropicStreamLedger` [src/free_claude_code/core/openai_responses/provider_stream.py:54-112]().
- **`ids.py`**: Manages ID generation for reasoning items and response objects [src/free_claude_code/core/openai_responses/ids.py:1-32]().

Sources: `src/free_claude_code/core/openai_responses/provider_input.py:41-105]`, `src/free_claude_code/core/openai_responses/provider_stream.py:54-112]()`.

---

## Gemini Native Request & Response

The `core/gemini/` package manages direct interaction with Google Gemini endpoints without routing through an OpenAI or Anthropic intermediate layer.

### Native Request Construction

`native_request.py` constructs native `GenerateContent` request bodies from `MessagesRequest` or `ChatRequest` structures, handling inline base64 images, structured output schemas (`responseMimeType`, `responseJsonSchema`), tool declarations, and thinking budgets (`thinkingConfig`) [src/free_claude_code/core/gemini/native_request.py:1-187]().

Sources: `src/free_claude_code/core/gemini/native_request.py:1-187]()`.

---

## Token Estimation, History Replay & Continuation

### Token Estimation (`core/anthropic/tokens.py`)

Token counting helpers (`get_token_count`) estimate token consumption for messages, system prompts, tool schemas, and thinking blocks using `tiktoken` tokenizer integration, providing safe fallback handling for specialized or unstructured content blocks [tests/api/test_request_utils.py:14-110]().

### History Replay & Continuation

The `core/history_replay.py` module handles assistant reasoning history replay across provider switches, managing signed reasoning blocks, protected payloads, and continuation seeds when streams are interrupted mid-flight.

Sources: `src/free_claude_code/core/anthropic/tokens.py:1-150]`, `src/free_claude_code/core/history_replay.py:1-100]`, `tests/api/test_request_utils.py:14-110]()`.

---

# Page: Provider Layer

# Provider Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/free_claude_code/providers/model_listing.py](src/free_claude_code/providers/model_listing.py)
- [src/free_claude_code/providers/openai_chat/provider.py](src/free_claude_code/providers/openai_chat/provider.py)
- [src/free_claude_code/providers/openai_codex/provider.py](src/free_claude_code/providers/openai_codex/provider.py)
- [src/free_claude_code/providers/runtime/factory.py](src/free_claude_code/providers/runtime/factory.py)
- [src/free_claude_code/providers/stream_recovery.py](src/free_claude_code/providers/stream_recovery.py)
- [tests/providers/support.py](tests/providers/support.py)
- [tests/providers/test_nvidia_nim_degraded_retry.py](tests/providers/test_nvidia_nim_degraded_retry.py)
- [tests/providers/test_openai_codex_provider.py](tests/providers/test_openai_codex_provider.py)
- [tests/providers/test_openai_compat_5xx_retry.py](tests/providers/test_openai_compat_5xx_retry.py)
- [tests/providers/test_streaming_errors.py](tests/providers/test_streaming_errors.py)

</details>



The Provider Layer is responsible for abstracting the differences between various LLM backends (NVIDIA NIM, OpenRouter, DeepSeek, Gemini, LM Studio, llama.cpp, etc.) and presenting a unified Anthropic-compatible Server-Sent Events (SSE) interface to the proxy server [src/free_claude_code/providers/base.py:27](). This allows coding agent harnesses like Claude Code to interact with non-Anthropic models seamlessly.

## Architecture & Provider Hierarchy

The system relies on a base abstraction (`BaseProvider`) and a runtime factory system managed by `ProviderRuntimeManager` [src/free_claude_code/runtime/provider_manager.py:93](), supporting hot-reloading via generation leases [src/free_claude_code/runtime/provider_manager.py:54]().

**Diagram: Provider Management and Implementation**
```mermaid
graph TD
    PRM["ProviderRuntimeManager [src/free_claude_code/runtime/provider_manager.py]"] --> PGEN["_ProviderGeneration [src/free_claude_code/runtime/provider_manager.py]"]
    PGEN --> PR["ProviderRuntime [src/free_claude_code/providers/runtime/__init__.py]"]
    PR --> OAI_CHAT["OpenAIChatProvider [src/free_claude_code/providers/openai_chat/provider.py]"]
    PR --> NIM["NvidiaNimProvider [src/free_claude_code/providers/nvidia_nim/__init__.py]"]
    PR --> CODEX["OpenAICodexProvider [src/free_claude_code/providers/openai_codex/provider.py]"]
    BASE["BaseProvider [src/free_claude_code/providers/base.py]"] --> OAI_CHAT
    BASE --> NIM
    BASE --> CODEX
```
**Sources:** [src/free_claude_code/runtime/provider_manager.py:93-124](), [src/free_claude_code/providers/base.py:27-55](), [src/free_claude_code/providers/openai_chat/provider.py:43-60]()

## Request Lifecycle Mapping

**Diagram: Natural Language to Code Entity Request Routing**
```mermaid
graph TD
    User["Agent Request [/v1/messages]"] --> App["Application Layer [src/free_claude_code/application/executor.py]"]
    App --> Trans["Transport Layer [src/free_claude_code/providers/openai_chat/transport.py]"]
    Trans --> Upstream["Upstream LLM API [chat.completions.create]"]
```
**Sources:** [src/free_claude_code/providers/openai_chat/transport.py:1-50]()

## 3.1 Provider Abstractions & Admission Control
All providers inherit from `BaseProvider` [src/free_claude_code/providers/base.py:27](). Admission control and concurrency limits are handled by `ProviderAdmissionController` [src/free_claude_code/providers/admission.py:53](), managing bulkheads, rate-limiting, and attempt loops.

For details, see [Provider Abstractions & Admission Control](#3.1).
**Sources:** [src/free_claude_code/providers/base.py:27-55](), [src/free_claude_code/providers/admission.py:53-110]()

## 3.2 Transports & Stream Failure Resolution
Per-protocol transports (`openai_chat`, `openai_responses`, `anthropic_messages`, `gemini`) manage wire formatting. The OpenAI SDK stream adapter and stream recovery mechanisms handle interruptions, keepalives, and failure reporting [src/free_claude_code/providers/openai_chat/transport.py:1-40]().

For details, see [Transports & Stream Failure Resolution](#3.2).
**Sources:** [src/free_claude_code/providers/openai_chat/transport.py:1-50]()

## 3.3 OpenAI Chat Provider & Profiles
`OpenAIChatProvider` [src/free_claude_code/providers/openai_chat/provider.py:43]() uses the declarative `OpenAIChatProfile` catalog to adapt over 50 OpenAI-compatible endpoints, handling behavior hooks, request policy building, output caps, and tool-name codecs.

For details, see [OpenAI Chat Provider & Profiles](#3.3).
**Sources:** [src/free_claude_code/providers/openai_chat/provider.py:43-93]()

## 3.4 NVIDIA NIM Provider
`NvidiaNimProvider` [src/free_claude_code/providers/nvidia_nim/__init__.py:1]() implements specialized behavior for NVIDIA inference microservices, including reasoning encoding, tool argument aliases, and degraded function handling.

For details, see [NVIDIA NIM Provider](#3.4).
**Sources:** [src/free_claude_code/providers/nvidia_nim/__init__.py:1-5]()

## 3.5 Specialized Provider Adapters
Dedicated adapters exist for specialized wire requirements, such as `OpenAICodexProvider` [src/free_claude_code/providers/openai_codex/provider.py:55]() for ChatGPT Codex, GitHub Copilot, Anthropic native, Gemini, DeepSeek, Groq, and local runners like LM Studio and Ollama.

For details, see [Specialized Provider Adapters](#3.5).
**Sources:** [src/free_claude_code/providers/openai_codex/provider.py:55-110]()

## 3.6 Model Discovery & Credential Validation
The model listing pipeline via `api/model_catalog` and provider runtime discovery queries upstream APIs or local status probes, validated by credential checkers and diagnostics (`fcc-doctor`).

For details, see [Model Discovery & Credential Validation](#3.6).
**Sources:** [src/free_claude_code/providers/model_listing.py:1-40]()

---

# Page: Provider Abstractions & Admission Control

# Provider Abstractions & Admission Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/free_claude_code/providers/admission.py](src/free_claude_code/providers/admission.py)
- [src/free_claude_code/providers/admission_policy.py](src/free_claude_code/providers/admission_policy.py)
- [src/free_claude_code/providers/admission_registry.py](src/free_claude_code/providers/admission_registry.py)
- [src/free_claude_code/providers/attempt_loop/attempt.py](src/free_claude_code/providers/attempt_loop/attempt.py)
- [src/free_claude_code/providers/attempt_loop/loop.py](src/free_claude_code/providers/attempt_loop/loop.py)
- [src/free_claude_code/providers/http.py](src/free_claude_code/providers/http.py)
- [tests/api/test_fallback_key_requests.py](tests/api/test_fallback_key_requests.py)
- [tests/api/test_retry_after_cooldown.py](tests/api/test_retry_after_cooldown.py)
- [tests/contracts/test_startup_import_boundaries.py](tests/contracts/test_startup_import_boundaries.py)
- [tests/providers/test_admission_reconfiguration.py](tests/providers/test_admission_reconfiguration.py)
- [tests/providers/test_attempt_loop.py](tests/providers/test_attempt_loop.py)
- [tests/providers/test_credential_admission.py](tests/providers/test_credential_admission.py)
- [tests/providers/test_model_admission.py](tests/providers/test_model_admission.py)
- [tests/providers/test_provider_admission.py](tests/providers/test_provider_admission.py)
- [tests/providers/test_provider_client_tool_discovery.py](tests/providers/test_provider_client_tool_discovery.py)
- [tests/providers/test_recovery_lifetime.py](tests/providers/test_recovery_lifetime.py)
- [tests/runtime/test_shared_provider_admission.py](tests/runtime/test_shared_provider_admission.py)

</details>



This page covers the core provider abstraction layer (`BaseProvider`), endpoint types, custom provider definitions, the admission and concurrency machinery (`ProviderAdmissionController`, `ProviderAdmissionRegistry`), attempt loops (`ProviderExecution`, `ProviderAttempt`), credential-scoped admission, HTTP client attempt plumbing (`ProviderAttemptScope`), and upstream rate-limit cooldown management (`Retry-After`).

---

## 1. BaseProvider & Provider Abstraction Hierarchy

The codebase decouples upstream inference providers from request handling through `BaseProvider` and its configuration schema.

### BaseProvider & Configuration
*   **BaseProvider**: Abstract base class defining initialization, model discovery (`list_model_infos`), invocation, and resource cleanup.
*   **ProviderConfig**: Encapsulates API identity (`api_key`, `base_url`), admission thresholds (`rate_limit`, `rate_window`, `max_concurrency`), and HTTP timeouts.

**Entity Relationship: Provider Abstraction Hierarchy**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Provider Backend"]
        B["Provider Configuration"]
    end

    subgraph "Code Entity Space"
        A --- C["BaseProvider [src/free_claude_code/providers/base.py:33-34]"]
        B --- D["ProviderConfig [src/free_claude_code/providers/base.py:12-17]"]
        C --> D
        C <|-- E["OpenAIChatProvider [src/free_claude_code/providers/openai_chat/provider.py:64-66]"]
        C <|-- F["NvidiaNimProvider [src/free_claude_code/providers/nvidia_nim/client.py:45-50]"]
    end
```
Sources: [src/free_claude_code/providers/base.py:12-34](), [src/free_claude_code/providers/openai_chat/provider.py:64-66]()

---

## 2. ProviderAdmissionController & Admission Registry

The system coordinates concurrency, rate limits, and failure backoffs via `ProviderAdmissionController` and `ProviderAdmissionRegistry`.

### Admission Limits & Registry
*   **ProviderAdmissionLimits**: Declares numerical constraints (`rate_limit`, `rate_window`, `max_concurrency`, `max_attempts`) initialized from global settings or reconfigured live [src/free_claude_code/providers/admission_policy.py]().
*   **ProviderAdmissionRegistry**: Maintains controllers partitioned by provider identifier and credential hash (`sha256(api_key)`), ensuring distinct retry and backoff states per API key while sharing capacity via `ProviderCapacityLimiter` [src/free_claude_code/providers/admission_registry.py:14-47]().

**Entity Relationship: Admission Registry & Capacity**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Global Admission Policy"]
        B["Per-Credential Controller"]
        C["Shared Capacity Limiter"]
    end

    subgraph "Code Entity Space"
        A --- D["ProviderAdmissionLimits [src/free_claude_code/providers/admission_policy.py]"]
        B --- E["ProviderAdmissionController [src/free_claude_code/providers/admission.py]"]
        C --- F["ProviderCapacityLimiter [src/free_claude_code/providers/admission_capacity.py]"]
        
        G["ProviderAdmissionRegistry [src/free_claude_code/providers/admission_registry.py:14-23]"] --> D
        G --> E
        G --> F
        E --> F
    end
```
Sources: [src/free_claude_code/providers/admission_registry.py:14-47](), [src/free_claude_code/providers/admission_capacity.py]()

---

## 3. Attempt Loop & Execution Lifecycle

Logical requests execute within a bounded physical attempt budget managed by `ProviderExecution` and `ProviderAttempt`.

### Execution Flow
1.  **Execution Start**: `controller.start_execution()` allocates a `ProviderExecution` [src/free_claude_code/providers/admission.py:109-129]() tracking remaining attempts and active operation kinds (`MODEL_DISCOVERY`, `GENERATION`, `CONTINUATION`).
2.  **Attempt Opening**: `execution.open_attempt(operation_kind)` requests a concurrency permit and rate-limit token from the `ProviderAdmissionController`.
3.  **Outcome Resolution**: 
    *   `attempt.accept()` commits successful completion.
    *   `attempt.fail(error)` classifies the exception, consults recovery policies, and calculates exponential backoff with jitter or cooldowns [src/free_claude_code/providers/admission.py:202-214]().

**Provider Execution Attempt Loop**

```mermaid
sequenceDiagram
    participant PE as ProviderExecution [src/free_claude_code/providers/admission.py:109]
    participant PAC as ProviderAdmissionController [src/free_claude_code/providers/admission.py]
    participant PA as ProviderAttempt [src/free_claude_code/providers/admission.py]
    participant API as Upstream API

    PE->>PAC: open_attempt(operation_kind)
    PAC-->>PE: ProviderAttempt Granted
    PE->>API: Physical HTTP Request
    alt Success
        API-->>PE: 200 OK
        PE->>PA: attempt.accept()
    else Transient Failure
        API-->>PE: 503 / 429
        PE->>PA: attempt.fail(error)
        PA->>PAC: Register Episode / Cooldown
        PAC-->>PE: Retry Allowed / Exhaused
    end
```
Sources: [src/free_claude_code/providers/admission.py:109-214]()

---

## 4. Credential Admission & Coordinated Cooldowns

When upstream returns rate limits or explicit `Retry-After` headers, the admission controller establishes a cooldown window.

*   **Credential Isolation**: Different API keys under the same provider maintain independent cooldown timers. Reordering or replacing keys does not flush active cooldowns attached to the physical credential [tests/providers/test_credential_admission.py:76-150]().
*   **Retry-After Parsing**: HTTP `Retry-After` headers (integer seconds or RFC 7231 datetimes) are parsed to block subsequent attempts on that credential until the cooldown expires [tests/api/test_retry_after_cooldown.py:39-75]().

Sources: [tests/providers/test_credential_admission.py:76-150](), [tests/api/test_retry_after_cooldown.py:39-75]()

---

## 5. HTTP Client Plumbing & Attempt Scopes

Network interactions bind transport resources to admitted attempts via `ProviderAttemptScope`.

*   **Resource Retention**: `ProviderAttemptScope.retain(resource)` associates streaming connections or HTTP clients with the active attempt [src/free_claude_code/providers/http.py:70-93]().
*   **Safe Cleanup**: `ProviderAttemptScope.aclose()` ensures streams are closed correctly upon failure or cancellation without masking the primary execution exception [src/free_claude_code/providers/http.py:119-133]().

Sources: [src/free_claude_code/providers/http.py:70-133]()

---

# Page: Transports & Stream Failure Resolution

# Transports & Stream Failure Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/free_claude_code/core/anthropic/passthrough.py](src/free_claude_code/core/anthropic/passthrough.py)
- [src/free_claude_code/core/anthropic/streaming/ledger.py](src/free_claude_code/core/anthropic/streaming/ledger.py)
- [src/free_claude_code/core/openai_responses/__init__.py](src/free_claude_code/core/openai_responses/__init__.py)
- [src/free_claude_code/providers/anthropic_messages/transport.py](src/free_claude_code/providers/anthropic_messages/transport.py)
- [src/free_claude_code/providers/failure_reporting.py](src/free_claude_code/providers/failure_reporting.py)
- [src/free_claude_code/providers/gemini/transport.py](src/free_claude_code/providers/gemini/transport.py)
- [src/free_claude_code/providers/openai_chat/stream_output.py](src/free_claude_code/providers/openai_chat/stream_output.py)
- [src/free_claude_code/providers/openai_chat/transport.py](src/free_claude_code/providers/openai_chat/transport.py)
- [src/free_claude_code/providers/openai_responses/transport.py](src/free_claude_code/providers/openai_responses/transport.py)
- [src/free_claude_code/providers/openai_stream.py](src/free_claude_code/providers/openai_stream.py)
- [src/free_claude_code/providers/recovery_policy/__init__.py](src/free_claude_code/providers/recovery_policy/__init__.py)
- [src/free_claude_code/providers/recovery_policy/decision.py](src/free_claude_code/providers/recovery_policy/decision.py)
- [src/free_claude_code/providers/recovery_policy/timing.py](src/free_claude_code/providers/recovery_policy/timing.py)
- [src/free_claude_code/providers/stream_failure_resolution/__init__.py](src/free_claude_code/providers/stream_failure_resolution/__init__.py)
- [src/free_claude_code/providers/stream_failure_resolution/decision.py](src/free_claude_code/providers/stream_failure_resolution/decision.py)
- [tests/api/test_hidden_retry_admission.py](tests/api/test_hidden_retry_admission.py)
- [tests/api/test_hidden_stream_retries.py](tests/api/test_hidden_stream_retries.py)
- [tests/api/test_midstream_model_fallback.py](tests/api/test_midstream_model_fallback.py)
- [tests/api/test_tool_call_buffer.py](tests/api/test_tool_call_buffer.py)
- [tests/api/test_tool_call_buffer_transports.py](tests/api/test_tool_call_buffer_transports.py)
- [tests/application/test_model_candidate_execution.py](tests/application/test_model_candidate_execution.py)
- [tests/contracts/test_import_boundaries.py](tests/contracts/test_import_boundaries.py)
- [tests/contracts/test_stream_contracts.py](tests/contracts/test_stream_contracts.py)
- [tests/core/anthropic/test_native_sse_framing.py](tests/core/anthropic/test_native_sse_framing.py)
- [tests/core/anthropic/test_stream_ledger.py](tests/core/anthropic/test_stream_ledger.py)
- [tests/providers/test_anthropic_native_forwarding.py](tests/providers/test_anthropic_native_forwarding.py)
- [tests/providers/test_lmstudio_prepared_guard.py](tests/providers/test_lmstudio_prepared_guard.py)
- [tests/providers/test_readable_history_negotiation.py](tests/providers/test_readable_history_negotiation.py)
- [tests/providers/test_recovery_failure_transitions.py](tests/providers/test_recovery_failure_transitions.py)
- [tests/providers/test_recovery_policy.py](tests/providers/test_recovery_policy.py)
- [tests/providers/test_sdk_stream_lifecycle.py](tests/providers/test_sdk_stream_lifecycle.py)
- [tests/providers/test_stream_failure_resolution.py](tests/providers/test_stream_failure_resolution.py)
- [tests/providers/test_stream_keepalives.py](tests/providers/test_stream_keepalives.py)
- [tests/providers/test_subagent_interception.py](tests/providers/test_subagent_interception.py)

</details>



This page documents the provider transport layer and the stream failure resolution mechanism within the codebase. It covers the four wire-protocol transports (`openai_chat`, `openai_responses`, `anthropic_messages`, and `gemini`), the OpenAI SDK stream adapter (`OpenAIStreamAdapter`), stream recovery policies, continuation seeds, keepalive monitoring, and failure reporting.

---

## 1. Per-Protocol Transports

The provider architecture abstracts upstream APIs through protocol-specific transport classes located in `src/free_claude_code/providers/`. Each transport maps uniform request parameters into protocol-native payloads, manages streaming execution via `run_attempts`, and handles protocol-specific error conditions.

### Transport Implementations

- **`OpenAIChatTransport`**: Executes Chat Completions wire requests (`src/free_claude_code/providers/openai_chat/transport.py` [src/free_claude_code/providers/openai_chat/transport.py:1-1367]()). It leverages the OpenAI SDK asynchronously and utilizes chat stream output adapters (`src/free_claude_code/providers/openai_chat/stream_output.py` [src/free_claude_code/providers/openai_chat/stream_output.py:1-706]()).
- **`OpenAIResponsesTransport`**: Executes Responses API requests over the official OpenAI SDK (`src/free_claude_code/providers/openai_responses/transport.py` [src/free_claude_code/providers/openai_responses/transport.py:1-681]()). It manages event adaptation, tool policies, and history negotiation.
- **`AnthropicMessagesTransport`**: Executes native Anthropic Messages HTTP requests over `httpx` with admitted recovery budgets (`src/free_claude_code/providers/anthropic_messages/transport.py` [src/free_claude_code/providers/anthropic_messages/transport.py:1-658]()).
- **`GeminiTransport`**: Executes native Google Gemini `GenerateContent` streaming attempts using shared execution and recovery primitives (`src/free_claude_code/providers/gemini/transport.py` [src/free_claude_code/providers/gemini/transport.py:1-299]()).

```mermaid
graph TD
    sub5[""RequestRouter / ProviderExecutor""] -->|Routing| T1[""OpenAIChatTransport""]
    sub5 -->|Routing| T2[""OpenAIResponsesTransport""]
    sub5 -->|Routing| T3[""AnthropicMessagesTransport""]
    sub5 -->|Routing| T4[""GeminiTransport""]
    
    T1 -->|SDK Chat| UP1[""OpenAI / Upstream Chat""]
    T2 -->|SDK Responses| UP2[""OpenAI / Upstream Responses""]
    T3 -->|HTTP POST| UP3[""Anthropic Messages API""]
    T4 -->|HTTP POST| UP4[""Google Gemini API""]
```

Sources: `src/free_claude_code/providers/openai_chat/transport.py`, `src/free_claude_code/providers/openai_responses/transport.py`, `src/free_claude_code/providers/anthropic_messages/transport.py`, `src/free_claude_code/providers/gemini/transport.py`

---

## 2. OpenAI SDK Stream Adapter & Keepalives

To bridge the official OpenAI SDK stream iterator with the application's asynchronous cleanup and read-timeout contracts, `OpenAIStreamAdapter` wraps SDK streams (`src/free_claude_code/providers/openai_stream.py` [src/free_claude_code/providers/openai_stream.py:1-44]()).

### Stream Read & Keepalive Handling

- **`OpenAIStreamAdapter`**: Implements `AsyncIterator` and manages stream lifespan via `aclose()` (`src/free_claude_code/providers/openai_stream.py` [src/free_claude_code/providers/openai_stream.py:14-44]()).
- **`read_stream_event`**: Enforces strict timeout bounds per read chunk while filtering out identifiable heartbeat/ping events (`_is_keepalive`, `src/free_claude_code/providers/openai_stream.py` [src/free_claude_code/providers/openai_stream.py:10-12]()). Upstream heartbeat traffic cannot extend the configured read timeout window (`tests/providers/test_stream_keepalives.py` [tests/providers/test_stream_keepalives.py:1-410]()).

```mermaid
graph TD
    SDKStream[""AsyncStream[EventT]""] -->|__anext__| OSA[""OpenAIStreamAdapter""]
    OSA -->|read_stream_event| RSE[""read_stream_event()""]
    RSE -->|Timeout Check| TO[""read_timeout_s Timer""]
    RSE -->|Is Keepalive?| KA[""_is_keepalive() / Ping Filter""]
    KA -->|Event Valid| Yield[""Emit Event to Consumer""]
```

Sources: `src/free_claude_code/providers/openai_stream.py`, `tests/providers/test_stream_keepalives.py`

---

## 3. Stream Failure Resolution & Recovery Decisions

When a stream iteration encounters a failure or interruption mid-stream, the decision-making components (`stream_failure_resolution` and `recovery_policy`) evaluate whether to retry transparently or abandon the stream attempt.

### Key Evaluation Functions

- **`next_step`**: Evaluates stream state, admission retry permissions, retryability flags, content release state, and normal stop conditions to return a `NextStep` decision (`NextStep.RETRY`, `NextStep.RECOVER`, or `NextStep.FAIL`) (`src/free_claude_code/providers/stream_failure_resolution/decision.py`()).
- **`can_restart`**: Validates whether an interrupted stream is eligible for a hidden retry or fallback candidate execution (`tests/providers/test_stream_failure_resolution.py` [tests/providers/test_stream_failure_resolution.py:1-70]()). A restart requires that no public content has been released yet (`released is False`), no normal stop was reached (`not normal_stop_seen`), the error is retryable (`retryable`), and remaining attempt budgets are positive (`attempts_remaining > 0`).

```mermaid
graph TD
    SF[""Stream Failure Encountered""] --> NS[""next_step()""]
    NS -->|Admission Retry & Retryable & Undelivered| RETRY[""NextStep.RETRY (Hidden Retry)""]
    NS -->|Admission Denied or Content Released| RECOVER[""NextStep.RECOVER (Midstream Fallback)""]
    NS -->|Before Attempt / Non-Retryable| FAIL[""NextStep.FAIL""]
```

Sources: `src/free_claude_code/providers/stream_failure_resolution/decision.py`, `tests/providers/test_stream_failure_resolution.py`

---

## 4. Continuation Seeds & Truncated Streams

When streams are cut off mid-generation (e.g. due to max token limits or protocol-level network drops), continuation seeds allow subsequent model candidates to resume context seamlessly.

- **`ContinuationSeed`**: Encapsulates the state required to seed a continuation request (`src/free_claude_code/core/stream_recovery.py`).
- **`ContinuationRequest`**: Injected into attempt plans (`AttemptPlan` in `src/free_claude_code/providers/gemini/transport.py` [src/free_claude_code/providers/gemini/transport.py:141-151](), `openai_chat`, and `openai_responses`) to adjust the outgoing request body, appending prior partial outputs or state anchors.
- **`TruncatedProviderStreamError`**: Raised when a provider stream terminates without a terminal lifecycle event, triggering the recovery decision loop (`src/free_claude_code/providers/openai_chat/transport.py` [src/free_claude_code/providers/openai_chat/transport.py:109-111]()).

Sources: `src/free_claude_code/providers/gemini/transport.py`, `src/free_claude_code/providers/openai_chat/transport.py`, `src/free_claude_code/core/stream_recovery.py`

---

## 5. Failure Reporting & Diagnostics

Failure reporting mechanisms classify upstream exceptions and record telemetry for admission control and cooling periods.

- **`FailureReporting`**: Configures transport attempt loops with read timeout boundaries and exception handlers (`src/free_claude_code/providers/failure_reporting.py`).
- **Classification Integration**: Transports rely on classification utilities to map raw protocol errors (such as `RetryableProviderProtocolError` or upstream status codes) into canonical execution failures (`ExecutionFailure`, `FailureKind`) (`src/free_claude_code/providers/failure_classification.py`).

Sources: `src/free_claude_code/providers/failure_reporting.py`, `src/free_claude_code/providers/failure_classification.py`

---

# Page: OpenAI Chat Provider & Profiles

# OpenAI Chat Provider & Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smoke/lib/server_runtime.py](smoke/lib/server_runtime.py)
- [src/free_claude_code/core/openai_responses/reasoning.py](src/free_claude_code/core/openai_responses/reasoning.py)
- [src/free_claude_code/providers/cloudflare/client.py](src/free_claude_code/providers/cloudflare/client.py)
- [src/free_claude_code/providers/deepseek/compat.py](src/free_claude_code/providers/deepseek/compat.py)
- [src/free_claude_code/providers/google_openai/__init__.py](src/free_claude_code/providers/google_openai/__init__.py)
- [src/free_claude_code/providers/google_openai/provider.py](src/free_claude_code/providers/google_openai/provider.py)
- [src/free_claude_code/providers/google_openai/reasoning.py](src/free_claude_code/providers/google_openai/reasoning.py)
- [src/free_claude_code/providers/google_openai/thought_signatures.py](src/free_claude_code/providers/google_openai/thought_signatures.py)
- [src/free_claude_code/providers/groq/client.py](src/free_claude_code/providers/groq/client.py)
- [src/free_claude_code/providers/openai_chat/__init__.py](src/free_claude_code/providers/openai_chat/__init__.py)
- [src/free_claude_code/providers/openai_chat/behavior.py](src/free_claude_code/providers/openai_chat/behavior.py)
- [src/free_claude_code/providers/openai_chat/output_cap.py](src/free_claude_code/providers/openai_chat/output_cap.py)
- [src/free_claude_code/providers/openai_chat/provider.py](src/free_claude_code/providers/openai_chat/provider.py)
- [src/free_claude_code/providers/openai_chat/request_policy.py](src/free_claude_code/providers/openai_chat/request_policy.py)
- [src/free_claude_code/providers/openai_codex/provider.py](src/free_claude_code/providers/openai_codex/provider.py)
- [src/free_claude_code/providers/stream_recovery.py](src/free_claude_code/providers/stream_recovery.py)
- [src/free_claude_code/providers/vertex/client.py](src/free_claude_code/providers/vertex/client.py)
- [tests/contracts/test_smoke_server_isolation.py](tests/contracts/test_smoke_server_isolation.py)
- [tests/providers/support.py](tests/providers/support.py)
- [tests/providers/test_cloudflare.py](tests/providers/test_cloudflare.py)
- [tests/providers/test_deepseek.py](tests/providers/test_deepseek.py)
- [tests/providers/test_groq.py](tests/providers/test_groq.py)
- [tests/providers/test_groq_reasoning.py](tests/providers/test_groq_reasoning.py)
- [tests/providers/test_groq_tpm.py](tests/providers/test_groq_tpm.py)
- [tests/providers/test_llamacpp.py](tests/providers/test_llamacpp.py)
- [tests/providers/test_lmstudio.py](tests/providers/test_lmstudio.py)
- [tests/providers/test_nvidia_nim_degraded_retry.py](tests/providers/test_nvidia_nim_degraded_retry.py)
- [tests/providers/test_open_router.py](tests/providers/test_open_router.py)
- [tests/providers/test_openai_chat_output_cap.py](tests/providers/test_openai_chat_output_cap.py)
- [tests/providers/test_openai_chat_usage.py](tests/providers/test_openai_chat_usage.py)
- [tests/providers/test_openai_codex_provider.py](tests/providers/test_openai_codex_provider.py)
- [tests/providers/test_openai_compat_5xx_retry.py](tests/providers/test_openai_compat_5xx_retry.py)
- [tests/providers/test_provider_transport_logging.py](tests/providers/test_provider_transport_logging.py)
- [tests/providers/test_streaming_errors.py](tests/providers/test_streaming_errors.py)
- [tests/providers/test_vertex.py](tests/providers/test_vertex.py)

</details>



The OpenAI Chat Provider acts as the primary shared adapter for backends implementing the OpenAI Chat Completions API. It uses a declarative `OpenAIChatProfile` catalog [providers/openai_chat/provider.py:39]() and behavior hooks [providers/openai_chat/behavior.py]() to handle diverse provider quirks across dozens of upstream services without requiring custom class definitions for each.

## OpenAIChatProvider Implementation & Lifecycle

The `OpenAIChatProvider` class [providers/openai_chat/provider.py:43-92]() inherits from `BaseProvider` [providers/base.py]() and manages client initialization, endpoint resolution, lifecycle cleanup, and model metadata discovery via `list_model_infos()` [providers/openai_chat/provider.py:100-142](). It composes an `OpenAIChatTransport` [providers/openai_chat/transport.py]() to handle chat completions streaming and request execution loops.

Sources: [providers/openai_chat/provider.py:1-100]()

## Declarative OpenAIChatProfile Catalog & Behavior Hooks

Profiles encapsulate the structural parameters required by different providers. `OpenAIChatBehavior` [providers/openai_chat/behavior.py]() intercepts requests and responses to inject provider-specific headers, adjust request payloads, and decode reasoning tokens.

**Natural Language to Code Entity Mapping: Profile Catalog**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NP1["DeepSeek API"]
        NP2["Groq API"]
        NP3["Mistral API"]
    end

    subgraph "Code Entity Space"
        P1["OPENAIC_CHAT_PROFILES (profiles.py)"]
        B1["OpenAIChatBehavior (behavior.py)"]
        TC["OpenAIChatTransport (transport.py)"]
    end

    NP1 -->|"maps to"| P1
    NP2 -->|"maps to"| P1
    NP3 -->|"maps to"| P1
    P1 -->|"instantiates"| B1
    B1 -->|"supplies rules to"| TC
```
Sources: [providers/openai_chat/profiles.py:1-150](), [providers/openai_chat/behavior.py:1-80]()

## Request Policy, Body Building & Output Caps

The `OpenAIChatRequestPolicy` configures how limits, tools, and options are serialized into the OpenAI payload. When upstream endpoints enforce strict output token ceilings, `clamp_output_tokens` and `parse_output_token_cap` [providers/openai_chat/output_cap.py:15-18]() parse `BadRequestError` messages to dynamically scale down `max_tokens` or `max_completion_tokens`.

Sources: [providers/openai_chat/request_policy.py:1-50](), [providers/openai_chat/output_cap.py:1-50]()

## Usage Mapping, Media Support & Reasoning Details

The adapter normalizes usage metrics (including prompt cache hits/writes), evaluates image or multimodal rejections via media support checks [tests/providers/test_open_router.py:66](), and extracts reasoning content or details from stream chunks.

Sources: [tests/providers/test_openai_chat_usage.py:1-40](), [tests/providers/test_open_router.py:50-80]()

## Tool-Name Codecs & Serialization

Tool names and IDs are transformed between Anthropic's strict wire expectations and the target provider's requirements using `OpenAIToolNameCodec` [tests/streaming_errors.py:24]() and reserved tool ID helpers [providers/openai_chat/transport.py:33]().

**Natural Language to Code Entity Mapping: Tool Codecs**
```mermaid
graph LR
    subgraph "Wire Protocol Space"
        AN["Anthropic Tool Calls"]
        ON["OpenAI Chat Completions"]
    end

    subgraph "Code Entity Space"
        Codec["OpenAIToolNameCodec (openai_tool_names.py)"]
        Runner["_OpenAIChatStreamRunner (transport.py)"]
    end

    AN -->|"translated by"| Codec
    Codec -->|"serialized for"| ON
    ON -->|"consumed by"| Runner
```
Sources: [tests/streaming_errors.py:24-34](), [providers/openai_chat/transport.py:30-50]()

---

# Page: NVIDIA NIM Provider

# NVIDIA NIM Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smoke/conftest.py](smoke/conftest.py)
- [smoke/lib/claude_cli_matrix.py](smoke/lib/claude_cli_matrix.py)
- [smoke/lib/report.py](smoke/lib/report.py)
- [smoke/lib/skips.py](smoke/lib/skips.py)
- [src/free_claude_code/providers/nvidia_nim/client.py](src/free_claude_code/providers/nvidia_nim/client.py)
- [src/free_claude_code/providers/nvidia_nim/models.py](src/free_claude_code/providers/nvidia_nim/models.py)
- [src/free_claude_code/providers/nvidia_nim/request_options.py](src/free_claude_code/providers/nvidia_nim/request_options.py)
- [src/free_claude_code/providers/nvidia_nim/retry.py](src/free_claude_code/providers/nvidia_nim/retry.py)
- [tests/contracts/test_nvidia_nim_cli_matrix.py](tests/contracts/test_nvidia_nim_cli_matrix.py)
- [tests/contracts/test_smoke_tiers.py](tests/contracts/test_smoke_tiers.py)
- [tests/providers/test_nvidia_nim.py](tests/providers/test_nvidia_nim.py)
- [tests/providers/test_nvidia_nim_reasoning.py](tests/providers/test_nvidia_nim_reasoning.py)
- [tests/providers/test_nvidia_nim_request.py](tests/providers/test_nvidia_nim_request.py)

</details>



The NVIDIA NIM provider enables the proxy to route LLM requests to NVIDIA's hosted inference endpoints. It extends the `OpenAIChatProvider` architecture via `NvidiaNimChatBehavior` and `NvidiaNimProvider`, providing specialized request adaptation, named reasoning encoding (`NIM_REASONING`), native tool argument aliasing, hosted model discovery filtering, chat-template retry recovery, and degraded-function/context-window failure classification.

Sources: [src/free_claude_code/providers/nvidia_nim/client.py:1-162](), [src/free_claude_code/providers/nvidia_nim/request_options.py:1-30]()

---

## 1. `NvidiaNimProvider` and `NvidiaNimChatBehavior` Architecture

The provider architecture separates HTTP/transport ownership from chat protocol adaptation. `NvidiaNimProvider` inherits from `OpenAIChatProvider` and initializes with a `ProviderConfig`, an admission controller, and an optional history cache [src/free_claude_code/providers/nvidia_nim/client.py:136-151](). It delegates chat semantics to `NvidiaNimChatBehavior`, which is configured with `NIM_REQUEST_POLICY` and `NO_REASONING` [src/free_claude_code/providers/nvidia_nim/client.py:49-60]().

```mermaid
graph TD
    subgraph "Natural Language / API Layer"
        Req["MessagesRequest (Anthropic / OpenAI)"]
    end

    subgraph "Code Entity Space (NvidiaNimProvider)"
        Prov["NvidiaNimProvider.stream_messages / stream_responses"]
        Behav["NvidiaNimChatBehavior"]
        Build["build_nim_request_body"]
        Final["apply_nim_request_options"]
        Prep["prepare_create_body"]
    end

    subgraph "Upstream NVIDIA NIM Endpoint"
        API["OpenAI-Compatible /v1/chat/completions"]
    end

    Req --> Prov
    Prov --> Behav
    Behav --> Build
    Build --> Final
    Final --> Prep
    Prep --> API
```

Sources: [src/free_claude_code/providers/nvidia_nim/client.py:48-162]()

---

## 2. Request Options & Reasoning Encoding

Request option building adapts Anthropic `MessagesRequest` inputs into OpenAI-compatible chat bodies optimized for NIM endpoints [src/free_claude_code/providers/nvidia_nim/request_options.py:1-108]().

### Request Policy & Sampling
`NIM_REQUEST_POLICY` defines `NIM` as the provider name, configures reasoning replay via `ReasoningReplayMode.REASONING_CONTENT`, and enforces `ANTHROPIC_DEFAULT_MAX_OUTPUT_TOKENS` [src/free_claude_code/providers/nvidia_nim/request_options.py:24-28](). The helper `build_nim_request_body()` wraps `build_openai_chat_request_body()` and applies `_apply_nim_messages_request_options()` [src/free_claude_code/providers/nvidia_nim/request_options.py:31-40]().

### Reasoning Encoding
`NIM_REASONING` maps `ReasoningEffort` enums to NIM's expected string values (`none` through `high`), setting `reasoning_effort` on the request body [src/free_claude_code/providers/nvidia_nim/request_options.py:18-22](). During request finalization in `apply_nim_request_options()`, conflicting client-side reasoning fields or chat template kwargs are stripped from `extra_body` to prevent upstream validation errors [src/free_claude_code/providers/nvidia_nim/request_options.py:75-96]().

Sources: [src/free_claude_code/providers/nvidia_nim/request_options.py:1-108]()

---

## 3. Tool Argument Aliases & Schema Sanitization

To support complex tool definitions and prevent schema validation failures on NIM models, the provider sanitizes tool schemas and handles argument aliasing [src/free_claude_code/providers/nvidia_nim/tool_schema.py:15-16]().

* **`prepare_create_body()`**: Strips private request metadata such as `NIM_TOOL_ARGUMENT_ALIASES_KEY` before dispatching the payload to the OpenAI client [src/free_claude_code/providers/nvidia_nim/client.py:87-89]().
* **`tool_argument_aliases()`**: Extracts and returns captured tool argument aliases from the request body [src/free_claude_code/providers/nvidia_nim/client.py:91-93]().
* **`sanitize_nim_tool_schemas()`**: Normalizes tool property definitions so that upstream NIM model parsers accept the JSON schema without rejecting strict or additional properties [src/free_claude_code/providers/nvidia_nim/request_options.py:61]().

Sources: [src/free_claude_code/providers/nvidia_nim/client.py:87-94](), [src/free_claude_code/providers/nvidia_nim/request_options.py:16-61]()

---

## 4. Hosted Model Exclusions

When `NvidiaNimProvider` queries hosted model discovery via `list_model_infos()`, it inspects whether the base URL matches `NVIDIA_NIM_DEFAULT_BASE` [src/free_claude_code/providers/nvidia_nim/client.py:153-160](). If matching the default hosted endpoint, it filters out models present in `HOSTED_MODEL_EXCLUSIONS` (such as deprecated endpoints, non-chat services, or models with known 404/410 behavior on hosted routes) [src/free_claude_code/providers/nvidia_nim/models.py:8-74]().

Sources: [src/free_claude_code/providers/nvidia_nim/client.py:136-160](), [src/free_claude_code/providers/nvidia_nim/models.py:8-74]()

---

## 5. Chat-Template Retry & Request Proposals

When communicating with NIM instances, certain model deployments reject explicit `chat_template` or `chat_template_kwargs` parameters with a `400 Bad Request` error. `NvidiaNimChatBehavior.retry_request_body()` intercepts these errors [src/free_claude_code/providers/nvidia_nim/client.py:95-117]():

```mermaid
graph TD
    subgraph "Natural Language / API Space"
    Err["OpenAI BadRequestError (400)"]
    end

    subgraph "Code Entity Space (NvidiaNimChatBehavior)"
        Check["NvidiaNimChatBehavior.retry_request_body"]
        Match["Check 'chat_template' in error text"]
        Clone["clone_body_without_chat_template (retry.py)"]
        Prop["Proposal(retry_body, 'dropped chat_template')"]
    end

    subgraph "Upstream Retry Execution"
        RetryAPI["Resend Request without chat_template"]
    end

    Err --> Check
    Check --> Match
    Match -->|"Found"| Clone
    Clone --> Prop
    Prop --> RetryAPI
```

* **`clone_body_without_chat_template()`**: Deep-copies the request body and safely removes `chat_template` and `chat_template_kwargs` from `extra_body` [src/free_claude_code/providers/nvidia_nim/retry.py:8-32]().
* **`Proposal`**: Returns a retry proposal with the downgraded body if stripping succeeded [src/free_claude_code/providers/nvidia_nim/client.py:111-116]().

Sources: [src/free_claude_code/providers/nvidia_nim/client.py:95-117](), [src/free_claude_code/providers/nvidia_nim/retry.py:1-32]()

---

## 6. Degraded-Function Handling & Failure Classification

NIM-specific error bodies returned during `400 Bad Request` or `500 Internal Server Error` responses are analyzed by `failure_override()` to map upstream error semantics into standardized execution failures [src/free_claude_code/providers/nvidia_nim/client.py:119-193]().

### Classification Rules
1. **Context Window Exhaustion**: Detected via `_is_context_window_exhaustion()`, matching error parameters where `max_tokens` triggers a negative minimum token constraint (`max_tokens must be at least 1, got -...`) [src/free_claude_code/providers/nvidia_nim/client.py:127-128](). This maps to `context_window_exceeded_provider_failure()` [src/free_claude_code/providers/nvidia_nim/client.py:128]().
2. **Degraded Function Overload**: Detected via `_is_degraded_function()`, matching error details where a function reference state equals `degraded function cannot be invoked` [src/free_claude_code/providers/nvidia_nim/client.py:129-132](). This maps to `overloaded_provider_failure()` (HTTP 529), triggering the proxy's attempt loopback and bulkheads [src/free_claude_code/providers/nvidia_nim/client.py:132]().

Sources: [src/free_claude_code/providers/nvidia_nim/client.py:119-193]()

---

# Page: Specialized Provider Adapters

# Specialized Provider Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/free_claude_code/core/openai_responses/chat_request.py](src/free_claude_code/core/openai_responses/chat_request.py)
- [src/free_claude_code/core/openai_responses/tool_adaptation.py](src/free_claude_code/core/openai_responses/tool_adaptation.py)
- [src/free_claude_code/core/openai_responses/tool_search.py](src/free_claude_code/core/openai_responses/tool_search.py)
- [src/free_claude_code/core/openai_responses/tools.py](src/free_claude_code/core/openai_responses/tools.py)
- [src/free_claude_code/providers/anthropic/provider.py](src/free_claude_code/providers/anthropic/provider.py)
- [src/free_claude_code/providers/anthropic_messages/wire.py](src/free_claude_code/providers/anthropic_messages/wire.py)
- [src/free_claude_code/providers/custom.py](src/free_claude_code/providers/custom.py)
- [src/free_claude_code/providers/endpoint.py](src/free_claude_code/providers/endpoint.py)
- [src/free_claude_code/providers/endpoint_types.py](src/free_claude_code/providers/endpoint_types.py)
- [src/free_claude_code/providers/gemini/client.py](src/free_claude_code/providers/gemini/client.py)
- [src/free_claude_code/providers/github_copilot/login.py](src/free_claude_code/providers/github_copilot/login.py)
- [src/free_claude_code/providers/github_copilot/native_cli.py](src/free_claude_code/providers/github_copilot/native_cli.py)
- [src/free_claude_code/providers/github_copilot/provider.py](src/free_claude_code/providers/github_copilot/provider.py)
- [src/free_claude_code/providers/github_copilot/sdk.py](src/free_claude_code/providers/github_copilot/sdk.py)
- [src/free_claude_code/providers/mistral/client.py](src/free_claude_code/providers/mistral/client.py)
- [src/free_claude_code/providers/open_router/client.py](src/free_claude_code/providers/open_router/client.py)
- [src/free_claude_code/providers/openai_api/provider.py](src/free_claude_code/providers/openai_api/provider.py)
- [src/free_claude_code/providers/openai_chat/media_support.py](src/free_claude_code/providers/openai_chat/media_support.py)
- [src/free_claude_code/providers/openai_chat/reasoning_details.py](src/free_claude_code/providers/openai_chat/reasoning_details.py)
- [src/free_claude_code/providers/openai_codex/auth.py](src/free_claude_code/providers/openai_codex/auth.py)
- [src/free_claude_code/providers/opencode/provider.py](src/free_claude_code/providers/opencode/provider.py)
- [src/free_claude_code/providers/request_correction/__init__.py](src/free_claude_code/providers/request_correction/__init__.py)
- [src/free_claude_code/providers/request_correction/corrector.py](src/free_claude_code/providers/request_correction/corrector.py)
- [src/free_claude_code/providers/request_correction/rejection.py](src/free_claude_code/providers/request_correction/rejection.py)
- [src/free_claude_code/providers/stream_read.py](src/free_claude_code/providers/stream_read.py)
- [tests/api/test_image_rejection_recovery.py](tests/api/test_image_rejection_recovery.py)
- [tests/api/test_initial_stream_holdback.py](tests/api/test_initial_stream_holdback.py)
- [tests/api/test_opencode_session_headers.py](tests/api/test_opencode_session_headers.py)
- [tests/api/test_openrouter_image_errors.py](tests/api/test_openrouter_image_errors.py)
- [tests/core/openai_responses/test_chat_request.py](tests/core/openai_responses/test_chat_request.py)
- [tests/core/openai_responses/test_client_tool_discovery.py](tests/core/openai_responses/test_client_tool_discovery.py)
- [tests/core/openai_responses/test_tool_adaptation.py](tests/core/openai_responses/test_tool_adaptation.py)
- [tests/core/openai_responses/test_tool_search.py](tests/core/openai_responses/test_tool_search.py)
- [tests/core/test_history_replay.py](tests/core/test_history_replay.py)
- [tests/core/test_history_switching.py](tests/core/test_history_switching.py)
- [tests/providers/test_anthropic_native_transport.py](tests/providers/test_anthropic_native_transport.py)
- [tests/providers/test_cerebras.py](tests/providers/test_cerebras.py)
- [tests/providers/test_cline_pass.py](tests/providers/test_cline_pass.py)
- [tests/providers/test_codestral.py](tests/providers/test_codestral.py)
- [tests/providers/test_fireworks.py](tests/providers/test_fireworks.py)
- [tests/providers/test_gemini.py](tests/providers/test_gemini.py)
- [tests/providers/test_github_copilot_login.py](tests/providers/test_github_copilot_login.py)
- [tests/providers/test_github_copilot_sdk.py](tests/providers/test_github_copilot_sdk.py)
- [tests/providers/test_huggingface.py](tests/providers/test_huggingface.py)
- [tests/providers/test_kilo.py](tests/providers/test_kilo.py)
- [tests/providers/test_kimi.py](tests/providers/test_kimi.py)
- [tests/providers/test_mistral.py](tests/providers/test_mistral.py)
- [tests/providers/test_openai_chat_media_support.py](tests/providers/test_openai_chat_media_support.py)
- [tests/providers/test_openai_codex_auth.py](tests/providers/test_openai_codex_auth.py)
- [tests/providers/test_openai_responses_transport.py](tests/providers/test_openai_responses_transport.py)
- [tests/providers/test_opencode.py](tests/providers/test_opencode.py)
- [tests/providers/test_static_credentials.py](tests/providers/test_static_credentials.py)
- [tests/providers/test_stream_failure_resolution_transports.py](tests/providers/test_stream_failure_resolution_transports.py)
- [tests/providers/test_vercel.py](tests/providers/test_vercel.py)
- [tests/providers/test_wafer.py](tests/providers/test_wafer.py)
- [tests/providers/test_zai.py](tests/providers/test_zai.py)
- [tests/providers/test_zenmux.py](tests/providers/test_zenmux.py)
- [tests/runtime/test_anthropic_provider_lifecycle.py](tests/runtime/test_anthropic_provider_lifecycle.py)

</details>



This page details the implementation of specialized provider adapters that extend beyond the generic OpenAI Chat profile. These adapters handle unique authentication schemes, proprietary wire protocols (such as Google Vertex/Gemini and Anthropic native), catalog-driven meta-routing (OpenCode, OpenRouter), and optimized integrations for specialized upstream providers (DeepSeek, Groq, Mistral/Codestral, Cerebras, Fireworks, Kimi, ZAI, Kilo, Zenmux, HuggingFace, Cloudflare, LM Studio, llama.cpp, and Ollama).

---

## 1. Provider Abstraction Model

All upstream integration drivers inherit from the abstract `BaseProvider` class [src/free_claude_code/providers/gemini/client.py:54-54]() and interact with the `ProviderAdmissionController` to govern rate limits, retries, and admission state [src/free_claude_code/providers/gemini/client.py:54-84](). Depending on the upstream wire protocol, specialized providers configure custom transports (`OpenAIChatTransport`, `OpenAIResponsesTransport`, or native HTTP clients) to normalize requests into unified `StreamOutput` streams [src/free_claude_code/providers/opencode/provider.py:81-132]().

### Diagram: Natural Language Space to Provider Classes
```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["User Messages Request / Prompt"]
    end

    subgraph "Code Entity Space"
        GP["GeminiProvider"]
        AP["AnthropicProvider"]
        OCP["OpenAICodexProvider"]
        OP["OpenCodeProvider"]
        ORP["OpenRouterProvider"]
        MP["MistralProvider"]
    end

    REQ --> GP
    REQ --> AP
    REQ --> OCP
    REQ --> OP
    REQ --> ORP
    REQ --> MP

    GP -- "stream_messages()" --> G_TRANS["GeminiTransport"]
    AP -- "stream_native_messages()" --> A_TRANS["AnthropicMessagesTransport"]
    OCP -- "stream_responses()" --> O_RESP["OpenAIResponsesTransport"]
    OP -- "catalog dispatch" --> OP_TRANS["OpenAIChatTransport"]
    ORP -- "OpenRouterProvider" --> OR_TRANS["OpenAIChatTransport"]
    MP -- "Mistral affinity headers" --> M_TRANS["OpenAIChatTransport"]
```
Sources: [src/free_claude_code/providers/gemini/client.py:54-84](), [src/free_claude_code/providers/anthropic/provider.py:102-129](), [src/free_claude_code/providers/opencode/provider.py:81-132](), [src/free_claude_code/providers/open_router/client.py:75-90](), [src/free_claude_code/providers/mistral/client.py:96-111]()

---

## 2. Native & Proprietary Protocol Adapters

### Google Gemini / Vertex (`GeminiProvider`)
The `GeminiProvider` implements direct interaction with Google's native `GenerateContent` streaming protocol rather than routing exclusively through OpenAI compatibility layers [src/free_claude_code/providers/gemini/client.py:1-84](). It projects Anthropic messages or OpenAI responses into Gemini's `contents` structure and supports inband thinking budgets, structured thought signatures, and grounding metadata [tests/providers/test_gemini.py:100-138]().
*   **Model Discovery**: Queries `${base_url}/models`, validating `generateContent` support and parsing input/output token limits [src/free_claude_code/providers/gemini/client.py:88-138]().
*   **Reasoning Projection**: Translates reasoning configurations into `generationConfig.thinkingConfig` parameters [tests/providers/test_gemini.py:67-73]().

### Anthropic Native (`AnthropicProvider`)
The `AnthropicProvider` manages direct connections to the Anthropic Messages API (`/v1/messages`), supporting native cache controls, ephemeral thinking blocks, server tools, and cookie isolation [src/free_claude_code/providers/anthropic/provider.py:102-149](), [tests/providers/test_anthropic_native_transport.py:33-93]().
*   **Reasoning Application**: Mutates request bodies via `_apply_native_reasoning` to inject correct thinking budgets and effort controls without violating core schema limits [src/free_claude_code/providers/anthropic/provider.py:55-100]().

### OpenAI Codex (`OpenAICodexProvider`)
Bridges ChatGPT subscription credentials via internal Codex endpoints using the OpenAI Responses API. It incorporates session-bound authentication tokens and specialized response collection presenters.

Sources: [src/free_claude_code/providers/gemini/client.py:54-138](), [src/free_claude_code/providers/anthropic/provider.py:55-149](), [tests/providers/test_gemini.py:100-138](), [tests/providers/test_anthropic_native_transport.py:33-93]()

---

## 3. Catalog & Meta-Providers

### OpenCode (`OpenCodeProvider`)
The `OpenCodeProvider` is a meta-adapter that dynamically fetches an upstream model catalog from `OPENCODE_CATALOG_URL` to route requests across different transport layers (`OpenAIChatTransport` or `OpenAIResponsesTransport`) depending on the declared model attributes [tests/providers/test_opencode.py:41-92](), [src/free_claude_code/providers/opencode/provider.py:81-132]().
*   **Session Propogation**: Extracts incoming session identifiers (such as `x-opencode-session` or `session-id`) and propagates them to upstream targets [src/free_claude_code/providers/opencode/provider.py:153-176]().

### OpenRouter (`OpenRouterProvider`)
Extends `OpenAIChatProvider` to manage cloud aggregator semantics [src/free_claude_code/providers/open_router/client.py:37-97]().
*   **Image Routing Failures**: Implements `OpenRouterChatBehavior` to intercept 404 image-routing rejections and reframe them as clean `INVALID_REQUEST` execution failures [src/free_claude_code/providers/open_router/client.py:37-53]().
*   **Reasoning Details**: Supports structured reasoning objects and pass-through parameters [src/free_claude_code/providers/open_router/client.py:100-105]().

Sources: [src/free_claude_code/providers/opencode/provider.py:81-176](), [src/free_claude_code/providers/open_router/client.py:37-127](), [tests/providers/test_opencode.py:41-92]()

---

## 4. Specialized OpenAI-Compatible Providers

Several upstream providers leverage the OpenAI Chat Completions transport but require distinct request body transformations, reasoning payload adjustments, or affinity headers.

### Mistral & Codestral (`MistralProvider`)
The `MistralProvider` utilizes `MistralChatBehavior` to apply prompt-cache affinity headers (`mistral_affinity_headers`) and shape reasoning parameters [src/free_claude_code/providers/mistral/client.py:31-94]().
*   **Model Discovery**: Inspects `max_context_length` and capability flags (`completion_chat`, `vision`) to build exact `ProviderModelInfo` definitions [tests/providers/test_mistral.py:60-97]().

### DeepSeek, Groq, Cerebras, Fireworks, Kimi, ZAI, Kilo, Zenmux, HuggingFace, Cloudflare, LM Studio, llama.cpp, Ollama
These adapters manage specific quirks:
*   **Token Usage Mapping**: DeepSeek maps prompt cache hit/miss metrics to Anthropic-compatible cache read tokens [src/free_claude_code/providers/deepseek/client.py:28-47]().
*   **Local Inference Runtimes (LM Studio, llama.cpp, Ollama)**: Map reasoning tokens and context sizes to `extra_body` configurations suitable for locally hosted execution engines.
*   **Aggregator & Hosted Options (Groq, Cerebras, Fireworks, Kimi, ZAI, Kilo, Zenmux, HuggingFace, Cloudflare)**: Handle customized rate limit cooldowns, tool-name codecs, and stream failure recovery policies.

### Diagram: Specialized Upstream Processing Pipeline
```mermaid
graph TD
    subgraph "Routing and Execution"
        PE["ProviderExecutor"]
        BASE["OpenAIChatProvider"]
    end

    subgraph "Behavior Extensions (Code Entity Space)"
        MB["MistralChatBehavior"]
        ORB["OpenRouterChatBehavior"]
        DSP["DeepSeek Client Adapter"]
    end

    subgraph "Upstream Targets"
        MIST["Mistral La Plateforme API"]
        OROUT["OpenRouter Aggregator"]
        DSEEK["DeepSeek Inference API"]
    end

    PE --> BASE
    BASE --> MB
    BASE --> ORB
    BASE --> DSP

    MB -- "mistral_affinity_headers()" --> MIST
    ORB -- "image_routing_rejected()" --> OROUT
    DSP -- "prompt_cache_hit_tokens" --> DSEEK
```
Sources: [src/free_claude_code/providers/mistral/client.py:31-142](), [src/free_claude_code/providers/open_router/client.py:37-97](), [tests/providers/test_mistral.py:60-97]()

---

# Page: Model Discovery & Credential Validation

# Model Discovery & Credential Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/test_admin_providers.py](e2e/test_admin_providers.py)
- [src/free_claude_code/api/admin_static/providers/SOURCES.md](src/free_claude_code/api/admin_static/providers/SOURCES.md)
- [src/free_claude_code/api/model_catalog.py](src/free_claude_code/api/model_catalog.py)
- [src/free_claude_code/cli/launchers/dsh.py](src/free_claude_code/cli/launchers/dsh.py)
- [src/free_claude_code/providers/credential_validation.py](src/free_claude_code/providers/credential_validation.py)
- [src/free_claude_code/providers/model_listing.py](src/free_claude_code/providers/model_listing.py)
- [src/free_claude_code/providers/runtime/discovery.py](src/free_claude_code/providers/runtime/discovery.py)
- [src/free_claude_code/runtime/diagnostics.py](src/free_claude_code/runtime/diagnostics.py)
- [src/free_claude_code/runtime/provider_manager.py](src/free_claude_code/runtime/provider_manager.py)
- [tests/api/test_model_listing.py](tests/api/test_model_listing.py)
- [tests/cli/test_doctor.py](tests/cli/test_doctor.py)
- [tests/cli/test_dsh_config.py](tests/cli/test_dsh_config.py)
- [tests/cli/test_dsh_launcher.py](tests/cli/test_dsh_launcher.py)
- [tests/providers/test_credential_validation.py](tests/providers/test_credential_validation.py)
- [tests/providers/test_discovery_errors.py](tests/providers/test_discovery_errors.py)
- [tests/providers/test_model_discovery.py](tests/providers/test_model_discovery.py)
- [tests/runtime/test_provider_manager.py](tests/runtime/test_provider_manager.py)

</details>



## Purpose and Scope
This page covers the model listing/discovery pipeline, the API model catalog projection (`[src/free_claude_code/api/model_catalog.py:1-145]()`), provider runtime discovery and management (`[src/free_claude_code/runtime/provider_manager.py:1-174]()`), local provider status probes, non-generating credential validation (`[src/free_claude_code/providers/credential_validation.py:1-40]()`), provider asset provenance (`[src/free_claude_code/api/admin_static/providers/SOURCES.md:1-62]()`), and `fcc-doctor` diagnostics (`[src/free_claude_code/runtime/diagnostics.py:1-40]()`).

Sources: [src/free_claude_code/api/model_catalog.py:1-145](), [src/free_claude_code/runtime/provider_manager.py:1-174](), [src/free_claude_code/providers/credential_validation.py:1-40](), [src/free_claude_code/api/admin_static/providers/SOURCES.md:1-62](), [src/free_claude_code/runtime/diagnostics.py:1-40]().

---

## Model Listing & Discovery Pipeline
The model discovery pipeline aggregates backend models from active provider instances, normalizes capabilities, and projects them into protocol-specific structures for downstream clients (`Claude Code`, `Claude Desktop`, `Messages`, `Responses`).

`build_models_list_response` in `[src/free_claude_code/api/model_catalog.py:132-145]()` acts as the entry point for `/v1/models`. It reads the cached model inventory using `read_model_catalog` and formats responses according to `ModelCatalogView` projections (`claude`, `claude-desktop`, `messages`, `responses`).

```mermaid
graph TD
    subgraph "Natural Language Space (Client Model Request)"
        CLIENT["Client GET /v1/models?view=claude"]
    end

    subgraph "Code Entity Space (Discovery Pipeline)"
        REQ["build_models_list_response()"] -->|"read_model_catalog()"| CAT["ModelCatalog"]
        CAT -->|"_build_claude_models_response()"| CLAUDE["Shortcut Models (Fable/Opus/Sonnet/Haiku)"]
        CAT -->|"supports_native_messages()"| VARIANTS["Discovered Gateway Variants"]
        CLAUDE --> OUT["ModelsListResponse"]
        VARIANTS --> OUT
    end

    CLIENT -.-> REQ
    OUT -.-> CLIENT
```
Sources: [src/free_claude_code/api/model_catalog.py:132-196](), [src/free_claude_code/application/model_catalog.py:1-12]().

Sources: [src/free_claude_code/api/model_catalog.py:1-196](), [src/free_claude_code/application/model_catalog.py:1-50]().

---

## Provider Runtime Discovery and Manager
`ProviderRuntimeManager` manages provider generations, concurrent background model refreshes, and progressive metadata availability (`[src/free_claude_code/runtime/provider_manager.py:163-174]()`).

Each generation (`_ProviderGeneration`) holds a `ProviderRuntime`, settings snapshot, and a `ProviderModelCache` (`[src/free_claude_code/runtime/provider_manager.py:56-90]`). `ProviderGenerationLease` coordinates acquisition, ensuring that model capabilities and token estimators are initialized safely before execution (`[src/free_claude_code/runtime/provider_manager.py:93-161]()`).

```mermaid
graph TD
    subgraph "Natural Language Space (Provider Lifecycle State)"
        START["Provider Initialization / Refresh"]
    end

    subgraph "Code Entity Space (Manager & Lease)"
        MGR["ProviderRuntimeManager"] -->|"acquire()"| LEASE["ProviderGenerationLease"]
        LEASE -->|"wait_for_token_estimation()"| GEN["_ProviderGeneration"]
        GEN -->|"cache"| PMC["ProviderModelCache"]
        GEN -->|"runtime"| PR["ProviderRuntime"]
        PR -->|"list_model_infos()"| PROV["BaseProvider implementations"]
    end

    START -.-> MGR
    PROV -.-> GEN
```
Sources: [src/free_claude_code/runtime/provider_manager.py:56-174]()

Sources: [src/free_claude_code/runtime/provider_manager.py:56-174](), [tests/runtime/test_provider_manager.py:91-140]().

---

## Credential Validation & Local Provider Status Probes
Credential validation checks user keys against authenticated upstream provider endpoints without consuming inference quota (`[src/free_claude_code/providers/credential_validation.py:1-30]()`).

`check_credentials` coordinates asynchronous HTTP GET requests using `_Probe` definitions (`[src/free_claude_code/providers/credential_validation.py:52-189]()`). Each probe specifies an authenticated endpoint path, response validator callable, and expected HTTP rejection status codes (such as `401 Unauthorized`).

| Provider ID | Probe Endpoint Path | Success Condition | Rejection Statuses |
| :--- | :--- | :--- | :--- |
| `anthropic` | `/models?limit=1` | `data` field is a list | `401` |
| `open_router` | `/key` | `data` field is a mapping | `401` |
| `deepseek` | `/user/balance` | `is_available` is bool & `balance_infos` is list | `401` |
| `gemini` | `https://generativelanguage.googleapis.com/...` | `models` field is a list | `400`, `403` |

Sources: [src/free_claude_code/providers/credential_validation.py:52-189](), [tests/providers/test_credential_validation.py:14-111]().

---

## Provider Logos and Asset Provenance
UI brand marks and favicons in `[src/free_claude_code/api/admin_static/providers/SOURCES.md:1-62]()` document upstream asset origins.
SVGs are sourced primarily from `Lobe Icons 1.95.0` under the MIT license, with native assets from upstream repos (such as `llama.cpp`) or published service icons (`[src/free_claude_code/api/admin_static/providers/SOURCES.md:5-7]()`).

Sources: [src/free_claude_code/api/admin_static/providers/SOURCES.md:1-62]().

---

## `fcc-doctor` Diagnostics
`fcc-doctor` collects comprehensive runtime, configuration, and model discovery diagnostics via `[src/free_claude_code/runtime/diagnostics.py:1-40]()`. It queries the local proxy status endpoint (`/admin/api/status`), validates schema projections, masks sensitive tokens, and verifies harness integrations (`[src/free_claude_code/runtime/diagnostics.py:150-203]()`).

Sources: [src/free_claude_code/runtime/diagnostics.py:1-203](), [tests/cli/test_doctor.py:26-74]().

---

# Page: CLI & Launcher Layer

# CLI & Launcher Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/free_claude_code/cli/commands.py](src/free_claude_code/cli/commands.py)
- [src/free_claude_code/cli/managed/claude.py](src/free_claude_code/cli/managed/claude.py)
- [src/free_claude_code/cli/managed/manager.py](src/free_claude_code/cli/managed/manager.py)
- [src/free_claude_code/cli/managed/session.py](src/free_claude_code/cli/managed/session.py)
- [src/free_claude_code/cli/process_registry.py](src/free_claude_code/cli/process_registry.py)
- [src/free_claude_code/cli/uvicorn_server.py](src/free_claude_code/cli/uvicorn_server.py)
- [src/free_claude_code/runtime/asgi.py](src/free_claude_code/runtime/asgi.py)
- [tests/cli/test_cli_ownership.py](tests/cli/test_cli_ownership.py)
- [tests/cli/test_entrypoints.py](tests/cli/test_entrypoints.py)
- [tests/cli/test_process_registry.py](tests/cli/test_process_registry.py)
- [tests/cli/test_progressive_launch.py](tests/cli/test_progressive_launch.py)
- [tests/cli/test_server_logging.py](tests/cli/test_server_logging.py)
- [tests/cli/test_server_shutdown.py](tests/cli/test_server_shutdown.py)

</details>



The CLI & Launcher Layer is responsible for spawning, controlling, and monitoring agent subprocesses. Instead of running a single monolithic agent, the proxy treats various agent CLIs (such as Claude Code, Aider, or Cline) as managed subprocesses. It injects environment variables to redirect their API calls back to the local proxy, captures their output streams, and manages their lifecycles.

This architecture allows the proxy to multiplex multiple independent conversations, each with its own workspace and session history, while providing a unified management interface via the Desktop app or Messaging bridge.

## High-Level Architecture

The system is divided into a managed session layer for high-level conversation logic, a launcher layer for agent-specific configuration, and a desktop layer for OS-level integration.

### System Flow Diagram
The following diagram illustrates how the entrypoint supervises server commands and agent process execution through `ServerSupervisor` and `ManagedClaudeSession`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt"]
        UI["Messaging / Desktop UI"]
    end

    subgraph "Code Entity Space: src/free_claude_code/cli/commands.py"
        Serve["serve()"]
        Supervisor["ServerSupervisor"]
    end

    subgraph "Code Entity Space: src/free_claude_code/cli/managed/session.py"
        Session["ManagedClaudeSession"]
        Proc["asyncio.subprocess.Process"]
    end

    User --> UI
    UI --> Serve
    Serve --> Supervisor
    Supervisor -->|"manages lifecycle"| Session
    Session -->|"asyncio.create_subprocess_exec()"| Proc
    
    Proc -->|"stdout (JSON stream)"| Session
    Session -->|"yield event"| UI
```
Sources: [src/free_claude_code/cli/commands.py:71-80](), [src/free_claude_code/cli/managed/session.py:30-146]()

## Key Subsystems

### Managed Claude Sessions
The `ManagedClaudeSession` class encapsulates a single agent subprocess (typically the Claude CLI) [src/free_claude_code/cli/managed/session.py:30-31](). It handles environment variable injection—such as setting proxy URLs—and asynchronous stream parsing. The manager maintains a pool of these sessions, mapping temporary IDs to real session IDs extracted from the CLI output.

**Key Responsibilities:**
*   **Subprocess Lifecycle:** Spawning, resuming, and gracefully stopping agent instances via `asyncio.create_subprocess_exec()` [src/free_claude_code/cli/managed/session.py:134-143]().
*   **Event Streaming:** Parsing `stdout` line-by-line and yielding JSON events via an async generator [src/free_claude_code/cli/managed/session.py:96-175]().
*   **Session Management:** Handling temp-to-real ID registration and session forking [src/free_claude_code/cli/managed/claude.py:18-24]().

For details, see [Managed Claude Sessions](#4.1).

Sources: [src/free_claude_code/cli/managed/session.py:30-175](), [src/free_claude_code/cli/managed/claude.py:18-24]()

### Agent Launchers
The codebase provides a suite of launcher wrappers (`fcc-*`) registered as console scripts in `pyproject.toml` [tests/cli/test_entrypoints.py:33-54](). These wrappers prepare the environment for specific agents by resolving binary paths, injecting proxy authentication tokens, and configuring agent-specific settings.

**Launcher Mapping:**
| Script | Target Agent | Primary Protocol |
| :--- | :--- | :--- |
| `fcc-claude` | Claude Code CLI [tests/cli/test_entrypoints.py:43]() | Anthropic Messages |
| `fcc-codex` | OpenAI Codex [tests/cli/test_entrypoints.py:44]() | OpenAI Responses |
| `fcc-pi` | Pi Assistant [tests/cli/test_entrypoints.py:45]() | OpenAI Chat / Anthropic |
| `fcc-aider` | Aider [tests/cli/test_entrypoints.py:53]() | Anthropic Messages |

For details, see [Agent Launchers](#4.2).

Sources: [tests/cli/test_entrypoints.py:33-54]()

### Desktop Application
The `fcc-desktop` GUI entrypoint provides a graphical surface for the proxy, primarily through system tray integration [tests/cli/test_entrypoints.py:55-57](). It manages the server process in the background and provides quick access to the Admin UI and logs.

**Key Responsibilities:**
*   **System Tray:** Platform-native tray icons and menus.
*   **Asset Management:** Exporting icons and creating desktop application bundles.
*   **Process Supervision:** Ensuring the proxy server starts and stops alongside the desktop shell.

For details, see [Desktop Application](#4.3).

Sources: [tests/cli/test_entrypoints.py:55-57]()

## Process Registry & Hygiene

To prevent orphaned or zombie subprocesses when the server is interrupted or terminated abruptly, the codebase implements a centralized process registry in `src/free_claude_code/cli/process_registry.py` [src/free_claude_code/cli/process_registry.py:1-6](). Every spawned process PID is registered and cleaned up via an `atexit` handler or explicit teardown [src/free_claude_code/cli/process_registry.py:21-36]().

### Process Registry Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        Cleanup["Proxy Shutdown / Ctrl+C"]
    end

    subgraph "Code Entity Space: src/free_claude_code/cli/process_registry.py"
        Reg["register_pid(pid: int)"]
        Store["_pids: set[int]"]
        Kill["kill_all_best_effort()"]
        Tree["kill_pid_tree_best_effort(pid)"]
    end

    subgraph "Code Entity Space: OS Subprocesses"
        TaskKill["taskkill /T /F (Windows)"]
        SigTerm["os.kill(pid, SIGTERM) (POSIX)"]
    end

    Cleanup --> Kill
    Reg -->|"adds PID"| Store
    Kill -->|"reads set"| Store
    Kill --> Tree
    Tree -->|"Windows"| TaskKill
    Tree -->|"POSIX"| SigTerm
```
Sources: [src/free_claude_code/cli/process_registry.py:16-77]()

**Key Responsibilities:**
*   **PID Tracking:** Maintaining an in-memory set of active subprocess PIDs with thread-safe locking [src/free_claude_code/cli/process_registry.py:16-36]().
*   **Graceful Shutdown:** Using platform-specific termination primitives (`taskkill` on Windows, `SIGTERM` on POSIX) to clean up entire process trees [src/free_claude_code/cli/process_registry.py:45-68]().
*   **Version Reporting:** Providing the `fcc-server --version` entrypoint that reports version info without loading the heavy FastAPI/uvicorn command runtime [tests/cli/test_entrypoints.py:64-99]().

Sources: [src/free_claude_code/cli/process_registry.py:1-77](), [tests/cli/test_entrypoints.py:64-99]()

## Launcher Environment Configuration

When spawning a subprocess or wrapping an agent CLI, launchers configure environment variables to redirect agent traffic back to the local proxy instance:

| Environment Variable | Purpose |
| :--- | :--- |
| `ANTHROPIC_BASE_URL` | Redirects Anthropic SDK calls to `http://127.0.0.1:{PORT}/v1`. |
| `OPENAI_BASE_URL` | Redirects OpenAI SDK calls to `http://127.0.0.1:{PORT}/v1`. |
| `NO_PROXY` | Bypasses external proxies for loopback destinations. |
| `FCC_OPEN_BROWSER` | Controls whether the launcher automatically triggers browser navigation to the Admin UI. |

Sources: [tests/cli/test_entrypoints.py:17-30](), [src/free_claude_code/cli/managed/session.py:33-54]()

---

# Page: Managed Claude Sessions

# Managed Claude Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/free_claude_code/cli/launchers/claude.py](src/free_claude_code/cli/launchers/claude.py)
- [src/free_claude_code/cli/managed/claude.py](src/free_claude_code/cli/managed/claude.py)
- [src/free_claude_code/cli/managed/manager.py](src/free_claude_code/cli/managed/manager.py)
- [src/free_claude_code/cli/managed/session.py](src/free_claude_code/cli/managed/session.py)
- [src/free_claude_code/cli/process_registry.py](src/free_claude_code/cli/process_registry.py)
- [src/free_claude_code/harnesses/claude.py](src/free_claude_code/harnesses/claude.py)
- [tests/cli/test_claude_launcher.py](tests/cli/test_claude_launcher.py)
- [tests/cli/test_cli.py](tests/cli/test_cli.py)
- [tests/cli/test_cli_manager_edge_cases.py](tests/cli/test_cli_manager_edge_cases.py)
- [tests/cli/test_cli_ownership.py](tests/cli/test_cli_ownership.py)
- [tests/cli/test_managed_claude.py](tests/cli/test_managed_claude.py)
- [tests/cli/test_process_registry.py](tests/cli/test_process_registry.py)
- [tests/harnesses/test_claude_integration.py](tests/harnesses/test_claude_integration.py)
- [tests/harnesses/test_integration_refresh.py](tests/harnesses/test_integration_refresh.py)
- [tests/harnesses/test_jetbrains_acp_integration.py](tests/harnesses/test_jetbrains_acp_integration.py)

</details>



The managed session layer is responsible for the lifecycle of `claude` CLI subprocesses. It abstracts the complexities of process spawning, environment configuration, JSON event streaming, process ownership via registration, and session persistence, allowing higher-level components (like messaging platforms) to interact with Claude Code as a persistent agent. This sub-package is located in `cli/managed/` [src/free_claude_code/cli/managed/session.py:1]().

Sources: [src/free_claude_code/cli/managed/session.py:1-16]()

## ManagedClaudeSession

The `ManagedClaudeSession` class manages a single persistent Claude Code CLI subprocess [src/free_claude_code/cli/managed/session.py:29-31](). It handles the translation of high-level task requests into specific shell commands and parses the resulting stream of JSON events.

### Subprocess Lifecycle & Process Registry
When `start_task` is called, `ManagedClaudeSession` configures the environment and spawns the `claude` command using `asyncio.create_subprocess_exec` [src/free_claude_code/cli/managed/session.py:117-143](). Once a valid process ID is acquired, it is immediately registered with the process registry via `register_pid(process.pid)` to ensure cleanup safety if the server terminates unexpectedly [src/free_claude_code/cli/managed/session.py:145-146](), [src/free_claude_code/cli/process_registry.py:30-36]().

Key environment variables configured via `build_managed_claude_env` include:
*   `ANTHROPIC_BASE_URL`: Points to the local proxy root URL [src/free_claude_code/harnesses/claude.py:14]().
*   `ANTHROPIC_AUTH_TOKEN`: The proxy authentication token [src/free_claude_code/harnesses/claude.py:15]().
*   `DISABLE_TELEMETRY`: Set to `1` to ensure privacy [src/free_claude_code/cli/managed/claude.py:110]().
*   `TERM`: Set to `dumb` to disable interactive terminal features [src/free_claude_code/cli/managed/claude.py:111]().
*   `PYTHONIOENCODING`: Set to `utf-8` [src/free_claude_code/cli/managed/claude.py:112]().

### Event Streaming & Session Extraction
The CLI is executed with `--output-format stream-json` [src/free_claude_code/cli/managed/claude.py:140](). `ManagedClaudeSession` reads from the process's `stdout` in 64KB chunks, assembles lines, and yields them as Python dictionaries via `parse_managed_claude_stdout_line` [src/free_claude_code/cli/managed/session.py:163-188](), [src/free_claude_code/cli/managed/claude.py:163-195](). To prevent deadlocks, `stderr` is drained concurrently in a bounded task (`_drain_stderr_bounded`), retaining at most 256KB for logging [src/free_claude_code/cli/managed/session.py:63-88]().

A critical responsibility is extracting the `session_id` generated by the CLI. `extract_managed_claude_session_id` monitors the event stream for fields like `session_id`, `sessionId`, or nested conversation IDs [src/free_claude_code/cli/managed/claude.py:197-221](). Once identified, this ID is yielded as a `session_info` event [src/free_claude_code/cli/managed/claude.py:192]().

### Fork-Session Support
`ManagedClaudeSession` supports the `--fork-session` flag [src/free_claude_code/cli/managed/claude.py:132-133](). When enabled via `start_task(..., fork_session=True)`, the CLI resumes an existing session but branches the history, allowing for non-destructive exploration of conversation paths [src/free_claude_code/cli/managed/claude.py:68, 132-133]().

Diagram: ManagedClaudeSession Subprocess Spawning and Process Registration Logic

```mermaid
graph TD
    subgraph "ManagedClaudeSession::start_task"
        A["start_task(prompt, session_id, fork_session)"] --> B{"Has session_id?"}
        B -- "No" --> C["Cmd: claude --model fable -p ..."]
        B -- "Yes" --> D{"fork_session?"}
        D -- "Yes" --> D1["Cmd: claude --resume {id} --fork-session --model fable -p ..."]
        D -- "No" --> D2["Cmd: claude --resume {id} --model fable -p ..."]
        C --> E["asyncio.create_subprocess_exec"]
        D1 --> E
        D2 --> E
        E --> F["register_pid(process.pid)"]
        F --> G["Read stdout (64KB chunks)"]
        G --> H["parse_managed_claude_stdout_line()"]
        H --> I{"Is session_info?"}
        I -- "Yes" --> J["Set session_id_extracted = True"]
        I -- "No" --> K["Yield JSON Event"]
        J --> K
    end
```
Sources: [src/free_claude_code/cli/managed/session.py:96-188](), [src/free_claude_code/cli/managed/claude.py:116-160](), [src/free_claude_code/cli/process_registry.py:30-36]()

## ManagedClaudeSessionManager

The `ManagedClaudeSessionManager` provides a pooling mechanism to support multiple concurrent conversations [src/free_claude_code/cli/managed/manager.py](). It maintains the mapping between internal tracking IDs and the real session IDs returned by the Claude CLI, alongside process registry ownership guarantees.

### Session ID Mapping
Because the real Claude `session_id` is only known *after* the process starts, the manager uses a temporary ID system:
1.  **Request**: A platform requests a session via `get_or_create_session` [src/free_claude_code/cli/managed/manager.py]() (tests/cli/test_cli_manager_edge_cases.py:23).
2.  **Creation**: If no ID exists, it generates a `pending_` UUID and instantiates a new `ManagedClaudeSession` [tests/cli/test_cli_manager_edge_cases.py:23]().
3.  **Registration**: Once the CLI outputs its real ID, `register_real_session_id` moves the session from `_pending_sessions` to `_sessions` and updates the `_temp_to_real` mapping [tests/cli/test_cli_manager_edge_cases.py:29]().

### Pool Management, Graceful Stop & Stats
The manager tracks the busy state of sessions to prevent concurrent tasks from colliding on the same subprocess [tests/cli/test_cli_manager_edge_cases.py:14](). During shutdown or explicit removal via `remove_session` or `stop_all`, sessions are gracefully stopped (`stop()`) and unregistered from `process_registry` [src/free_claude_code/cli/process_registry.py:38-42](), [tests/cli/test_cli_manager_edge_cases.py:67-122]().

Session Identification Mapping:

| ID Type | Source | Example | Role |
| :--- | :--- | :--- | :--- |
| **Temporary ID** | `ManagedClaudeSessionManager` | `pending_a1b2c3d4` | Used by Messaging Platform before CLI starts [tests/cli/test_cli_manager_edge_cases.py:23](). |
| **Real Session ID** | `claude` CLI Output | `67890-abcd-efgh` | Used for `--resume` and `--fork-session` [tests/cli/test_cli_manager_edge_cases.py:29](). |

Diagram: Entity Space Mapping from Manager to Subprocess Registry

```mermaid
graph LR
    subgraph "ManagedClaudeSessionManager"
        M["._sessions"]
        P["._pending_sessions"]
        T["._temp_to_real"]
    end

    subgraph "ManagedClaudeSession"
        S1["ManagedClaudeSession Instance A"]
        S2["ManagedClaudeSession Instance B"]
    end

    subgraph "process_registry"
        Reg["_pids set"]
    end

    subgraph "OS Subprocesses"
        Proc1["claude (PID: 123)"]
        Proc2["claude (PID: 456)"]
    end

    M -->|"Maps Real ID"| S1
    P -->|"Maps Temp ID"| S2
    T -->|"Links IDs"| M
    S1 -->|"registers pid"| Reg
    S2 -->|"registers pid"| Reg
    Reg -->|"tracks"| Proc1
    Reg -->|"tracks"| Proc2
```
Sources: [src/free_claude_code/cli/process_registry.py:16-36](), [tests/cli/test_cli_manager_edge_cases.py:7-126]()

## Execution Data Flow

Diagram: Natural Language to CLI Execution Bridge

```mermaid
sequenceDiagram
    participant P as MessagingPlatform
    participant M as ManagedClaudeSessionManager
    participant S as ManagedClaudeSession
    participant C as Claude CLI (Subprocess)
    participant R as process_registry

    P->>M: get_or_create_session(session_id=None)
    M-->>P: (session, temp_id, is_new=True)
    
    P->>S: start_task(prompt="Hello", session_id=temp_id)
    S->>C: spawn: claude -p "Hello" --output-format stream-json
    C->>R: register_pid(process.pid)
    
    C-->>S: stdout: {"type": "session_info", "session_id": "real_99"}
    S-->>P: yield event (type: session_info)
    P->>M: register_real_session_id(temp_id, "real_99")
    
    C-->>S: stdout: {"type": "assistant", "message": {...}}
    S-->>P: yield event (type: assistant)
    
    C-->>S: exit code 0
    S-->>R: unregister_pid(process.pid)
    S-->>P: yield event (type: exit)
```
Sources: [src/free_claude_code/cli/managed/session.py:96-188](), [src/free_claude_code/cli/process_registry.py:30-43](), [tests/cli/test_cli_manager_edge_cases.py:7-30]()

## Key Functions and Classes

### ManagedClaudeSession
*   `__init__(...)`: Initializes paths, configuration, and process synchronization locks [src/free_claude_code/cli/managed/session.py:33-60]().
*   `start_task(...)`: Core async generator running the CLI subprocess and yielding parsed JSON events [src/free_claude_code/cli/managed/session.py:96-188]().
*   `stop()`: Gracefully stops the session, issuing process termination signals and cleaning up registry state [src/free_claude_code/cli/managed/session.py]().
*   `_drain_stderr_bounded(...)`: Concurrent task draining `stderr` to prevent pipe blockages while capping memory consumption [src/free_claude_code/cli/managed/session.py:63-88]().

### ManagedClaudeSessionManager
*   `get_or_create_session(session_id)`: Retrieves an existing session or initializes a pending managed session [tests/cli/test_cli_manager_edge_cases.py:23]().
*   `register_real_session_id(...)`: Finalizes mapping once the CLI outputs its actual session ID [tests/cli/test_cli_manager_edge_cases.py:29]().
*   `remove_session(session_id)`: Stops and removes a session from the internal pools [tests/cli/test_cli_manager_edge_cases.py:67-90]().
*   `stop_all()`: Gracefully terminates all managed sessions during system shutdown, accumulating any encountered errors [tests/cli/test_cli_manager_edge_cases.py:100-122]().

### Process Registry (`cli/process_registry.py`)
*   `register_pid(pid)`: Tracks a spawned subprocess ID and ensures an `atexit` cleanup handler is registered [src/free_claude_code/cli/process_registry.py:21-36]().
*   `unregister_pid(pid)`: Removes a PID from tracking upon clean exit [src/free_claude_code/cli/process_registry.py:38-43]().
*   `kill_pid_tree_best_effort(pid)`: Recursively terminates a process and its child tree (using `taskkill /T /F` on Windows or `SIGTERM` on POSIX) [src/free_claude_code/cli/process_registry.py:45-68]().
*   `kill_all_best_effort()`: Safety net executing tree termination across all active tracked PIDs [src/free_claude_code/cli/process_registry.py:70-77]().

Sources: [src/free_claude_code/cli/managed/session.py:33-250](), [src/free_claude_code/cli/process_registry.py:1-77](), [tests/cli/test_cli_manager_edge_cases.py:7-126]()

---

# Page: Agent Launchers

# Agent Launchers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/test_antigravity_integration.py](e2e/test_antigravity_integration.py)
- [smoke/installers/test_antigravity_installers.py](smoke/installers/test_antigravity_installers.py)
- [smoke/product/test_antigravity_cli_live.py](smoke/product/test_antigravity_cli_live.py)
- [src/free_claude_code/api/model_catalog.py](src/free_claude_code/api/model_catalog.py)
- [src/free_claude_code/cli/launchers/agy.py](src/free_claude_code/cli/launchers/agy.py)
- [src/free_claude_code/cli/launchers/aider.py](src/free_claude_code/cli/launchers/aider.py)
- [src/free_claude_code/cli/launchers/aider_config.py](src/free_claude_code/cli/launchers/aider_config.py)
- [src/free_claude_code/cli/launchers/cline.py](src/free_claude_code/cli/launchers/cline.py)
- [src/free_claude_code/cli/launchers/cline_config.py](src/free_claude_code/cli/launchers/cline_config.py)
- [src/free_claude_code/cli/launchers/codex.py](src/free_claude_code/cli/launchers/codex.py)
- [src/free_claude_code/cli/launchers/common.py](src/free_claude_code/cli/launchers/common.py)
- [src/free_claude_code/cli/launchers/dsh.py](src/free_claude_code/cli/launchers/dsh.py)
- [src/free_claude_code/cli/launchers/hermes.py](src/free_claude_code/cli/launchers/hermes.py)
- [src/free_claude_code/cli/launchers/hermes_config.py](src/free_claude_code/cli/launchers/hermes_config.py)
- [src/free_claude_code/cli/launchers/opencode_config.py](src/free_claude_code/cli/launchers/opencode_config.py)
- [src/free_claude_code/cli/launchers/pi.py](src/free_claude_code/cli/launchers/pi.py)
- [src/free_claude_code/cli/launchers/pi_extension.ts](src/free_claude_code/cli/launchers/pi_extension.ts)
- [src/free_claude_code/cli/launchers/runner.py](src/free_claude_code/cli/launchers/runner.py)
- [src/free_claude_code/cli/local_http.py](src/free_claude_code/cli/local_http.py)
- [src/free_claude_code/runtime/codex_catalog.py](src/free_claude_code/runtime/codex_catalog.py)
- [tests/api/test_model_listing.py](tests/api/test_model_listing.py)
- [tests/cli/test_agy_launcher.py](tests/cli/test_agy_launcher.py)
- [tests/cli/test_aider_config.py](tests/cli/test_aider_config.py)
- [tests/cli/test_cline_launcher.py](tests/cli/test_cline_launcher.py)
- [tests/cli/test_codex_model_catalog.py](tests/cli/test_codex_model_catalog.py)
- [tests/cli/test_dsh_config.py](tests/cli/test_dsh_config.py)
- [tests/cli/test_dsh_launcher.py](tests/cli/test_dsh_launcher.py)
- [tests/cli/test_hermes_config.py](tests/cli/test_hermes_config.py)
- [tests/cli/test_hermes_launcher.py](tests/cli/test_hermes_launcher.py)
- [tests/cli/test_local_http.py](tests/cli/test_local_http.py)
- [tests/cli/test_opencode_launcher.py](tests/cli/test_opencode_launcher.py)
- [tests/cli/test_pi_extension.py](tests/cli/test_pi_extension.py)

</details>



Agent Launchers (`fcc-*` scripts) provide a zero-configuration, seamless experience for pointing various AI coding agents and harnesses at the local Free Claude Code proxy server. These entrypoints handle binary resolution, environment variable injection, per-agent config generation, local proxy loopback bypass, and shared execution wrapping.

Sources: [src/free_claude_code/cli/launchers/codex.py:1-47](), [src/free_claude_code/cli/launchers/pi.py:1-70](), [src/free_claude_code/cli/launchers/cline.py:1-78]()

---

## Overview and Shared Runner Architecture

The CLI launchers are structured around a shared runner module that standardizes proxy pre-flight probing, environment assembly, temporary file lifecycle management, and subprocess invocation.

| Launcher Module | Target Agent | Primary Integration Mechanism | File Path |
| :--- | :--- | :--- | :--- |
| `fcc-codex` | OpenAI Codex CLI | Responses API + persistent temporary catalog JSON | [src/free_claude_code/cli/launchers/codex.py:1-47]() |
| `fcc-pi` | Perplexity Pi | Bundled TypeScript extension (`pi_extension.ts`) + env injection | [src/free_claude_code/cli/launchers/pi.py:1-70]() |
| `fcc-cline` | Cline CLI | Ephemeral provider settings + Hub discovery isolation | [src/free_claude_code/cli/launchers/cline.py:1-78](), [tests/cli/test_cline_launcher.py:1-168]() |
| `fcc-opencode` | OpenCode | v2 configuration overlay + JSON capabilities projection | [src/free_claude_code/cli/launchers/opencode_config.py:1-112]() |
| `fcc-hermes` | Hermes Agent | Custom provider injection + auxiliary task config | [src/free_claude_code/cli/launchers/hermes_config.py:1-136]() |

Sources: [src/free_claude_code/cli/launchers/codex.py:1-47](), [src/free_claude_code/cli/launchers/pi.py:1-70](), [src/free_claude_code/cli/launchers/cline.py:1-78](), [src/free_claude_code/cli/launchers/opencode_config.py:1-112](), [src/free_claude_code/cli/launchers/hermes_config.py:1-136]()

---

## Binary Resolution & Local HTTP Helper

Launchers rely on robust binary discovery and network isolation helpers to guarantee reliable subprocess communication.

### Binary Resolution
Using `shutil.which` or platform-specific registry/PATH checks, launchers locate the target agent executable. If the binary is missing, they print a standardized installation hint and exit with a non-zero status.

### Local HTTP Bypass (`local_http.py`)
To prevent system-level proxies or corporate VPN configurations from intercepting local loopback traffic between the agent subprocess and the FCC proxy, launchers use `local_http` helpers to populate `NO_PROXY`, `HTTP_PROXY`, and `HTTPS_PROXY` exclusions for `127.0.0.1` and `localhost`.

Sources: [src/free_claude_code/cli/launchers/pi.py:1-70](), [src/free_claude_code/cli/launchers/cline.py:1-78]()

---

## Per-Agent Configuration Writers and Env Injection

Different agent harnesses expect configurations delivered via distinct modalities: environment variables, JSON files in a home directory, or dynamic extension scripts.

### Perplexity Pi (`pi_extension.ts` & `pi.py`)
The Pi launcher injects `FCC_PI_BASE_URL` and `FCC_PI_API_KEY` into the client environment and passes the bundled TypeScript extension `pi_extension.ts` via the `-e` flag [src/free_claude_code/cli/launchers/pi.py:27-53](). 
The extension (`pi_extension.ts`) fetches the model catalog from `/v1/models?view=messages`, projects capabilities via `projectFccModels`, and intercepts thinking effort configuration before upstream transmission [src/free_claude_code/cli/launchers/pi_extension.ts:69-192]().

### OpenCode (`opencode_config.py`)
`fcc-opencode` translates the FCC model inventory into OpenCode v2 configuration payloads containing `@opencode/ai/providers/openai/responses`, capability limits, window budgets, and safety policy overrides [src/free_claude_code/cli/launchers/opencode_config.py:25-87]().

### Cline (`cline.py` & `cline_config.py`)
`fcc-cline` writes isolated provider settings and model catalogs to a secure temporary directory, while overriding `CLINE_HUB_DISCOVERY_PATH` to ensure process-local session isolation away from user-run Cline Hub instances [src/free_claude_code/cli/launchers/cline.py:25-60]().

### Hermes (`hermes_config.py`)
`fcc-hermes` generates a secret-free managed overlay containing custom provider mappings (`fcc-<nonce>`), model metadata overrides, and pre-configured auxiliary task bindings for downstream tools [src/free_claude_code/cli/launchers/hermes_config.py:48-110]().

Sources: [src/free_claude_code/cli/launchers/pi.py:27-53](), [src/free_claude_code/cli/launchers/pi_extension.ts:69-192](), [src/free_claude_code/cli/launchers/opencode_config.py:25-87](), [src/free_claude_code/cli/launchers/cline.py:25-60](), [src/free_claude_code/cli/launchers/hermes_config.py:48-110]()

---

## Launcher Execution Flow and Entity Mapping

The following diagrams illustrate the bridge between natural language launcher execution requests and the underlying code entities.

### Launcher Execution Flow & Process Spawning
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User runs fcc-cline or fcc-pi"]
        Error["Startup Abort / Missing Binary"]
    end

    subgraph "Code Entity Space: cli/launchers/"
        PiLauncher["pi.py: launch()"]
        ClineLauncher["cline.py: _configure()"]
        PiExt["pi_extension.ts: projectFccModels()"]
        ClineCfg["cline_config.py: build_cline_config()"]
        Runner["runner.py: launch_harness()"]
    end

    subgraph "System / OS Process Space"
        Binary["Agent Binary (pi / cline)"]
        ProxyServer["FastAPI Proxy Server (/v1/models)"]
    end

    User --> Runner
    Runner --> PiLauncher
    Runner --> ClineLauncher
    PiLauncher -- "Infers Binary & -e" --> Binary
    ClineLauncher --> ClineCfg
    ClineCfg -- "Writes providers.json" --> Binary
    PiExt -- "Fetches catalog" --> ProxyServer
    Binary -- "HTTP Subprocess" --> ProxyServer
```
Sources: [src/free_claude_code/cli/launchers/pi.py:1-70](), [src/free_claude_code/cli/launchers/cline.py:1-78](), [src/free_claude_code/cli/launchers/opencode_config.py:1-112]()

### Configuration Handoff Sequence
```mermaid
sequenceDiagram
    participant User as User Shell
    participant Launcher as fcc-cline / fcc-pi
    participant ConfigWriter as build_cline_config() / pi_extension.ts
    participant Subprocess as Agent Subprocess
    participant Proxy as FastAPI Proxy

    User->>Launcher: Invoke launcher command
    Launcher->>Proxy: Probe /health & fetch /v1/models
    Proxy-->>Launcher: Return catalog snapshot
    Launcher->>ConfigWriter: Build provider config & token env
    ConfigWriter-->>Launcher: Save ephemeral files / env dict
    Launcher->>Subprocess: Spawn with modified environment & flags
    Subprocess->>Proxy: Egress API requests (Responses / Messages API)
    Proxy-->>Subprocess: Stream responses back
```
Sources: [src/free_claude_code/cli/launchers/cline.py:25-60](), [src/free_claude_code/cli/launchers/pi_extension.ts:108-143]()

---

# Page: Desktop Application

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/free-claude-code-wordmark-dark.svg](assets/free-claude-code-wordmark-dark.svg)
- [assets/free-claude-code-wordmark-light.svg](assets/free-claude-code-wordmark-light.svg)
- [src/free_claude_code/assets/app-icon.icns](src/free_claude_code/assets/app-icon.icns)
- [src/free_claude_code/assets/app-icon.ico](src/free_claude_code/assets/app-icon.ico)
- [src/free_claude_code/assets/app-icon.png](src/free_claude_code/assets/app-icon.png)
- [src/free_claude_code/assets/app-icon.svg](src/free_claude_code/assets/app-icon.svg)
- [src/free_claude_code/cli/desktop_assets.py](src/free_claude_code/cli/desktop_assets.py)
- [src/free_claude_code/cli/desktop_entrypoint.py](src/free_claude_code/cli/desktop_entrypoint.py)
- [src/free_claude_code/cli/desktop_tray.py](src/free_claude_code/cli/desktop_tray.py)
- [src/free_claude_code/core/windows_dpi.py](src/free_claude_code/core/windows_dpi.py)
- [src/free_claude_code/runtime/native_folder_dialog.py](src/free_claude_code/runtime/native_folder_dialog.py)
- [tests/cli/test_desktop_assets.py](tests/cli/test_desktop_assets.py)
- [tests/core/test_windows_dpi.py](tests/core/test_windows_dpi.py)
- [tests/runtime/test_native_folder_dialog.py](tests/runtime/test_native_folder_dialog.py)

</details>



The Free Claude Code (FCC) desktop application (`fcc-desktop`) provides a platform-native interface for managing the background proxy server. It integrates with the system tray (Windows) and menu bar (macOS), handles high-resolution packaged asset exports, provides native folder selection dialogs for code sessions, and ensures crisp rendering via Windows DPI awareness handling.

## Purpose and Scope

This page documents the implementation of the desktop support layers within the codebase, covering CLI entrypoints, status area tray controllers, icon management utilities, platform-native folder selection dialogs, and Windows DPI scaling hooks.

Sources: `src/free_claude_code/cli/desktop_entrypoint.py:1-11`, `src/free_claude_code/cli/desktop_tray.py:1-11`, `src/free_claude_code/runtime/native_folder_dialog.py:1-10`.

## Desktop Entrypoint & Tray Integration

The entrypoint for the desktop shell is defined in `src/free_claude_code/cli/desktop_entrypoint.py`, which parses arguments (`--export-icon`, `--install-macos-app`, `--auto-started`), enforces platform support constraints (macOS and Windows only), invokes DPI awareness setup, and hands off execution to the tray controller [src/free_claude_code/cli/desktop_entrypoint.py:12-40]().

### Tray Controller (`desktop_tray.py`)

The `PystrayDesktopTray` class in `src/free_claude_code/cli/desktop_tray.py` utilizes the `pystray` library to construct the status bar icon and dropdown menu [src/free_claude_code/cli/desktop_tray.py:13-29](). It delegates lifecycle events to the shared `DesktopController` [src/free_claude_code/cli/desktop_tray.py:16-28]().

**Desktop Launch and Tray Control Flow**
```mermaid
graph TD
    subgraph "Entry Space"
        Start["launch(argv)"] --> CheckArgs["desktop_entrypoint.py"]
        CheckArgs -- "--export-icon" --> Export["export_app_icon()"]
        CheckArgs -- "--install-macos-app" --> Install["macos_app.install()"]
        CheckArgs -- "Default / --auto-started" --> DPI["enable_dpi_awareness()"]
    end

    subgraph "Tray Space"
        DPI --> LaunchTray["desktop_tray.launch()"]
        LaunchTray --> Tray["PystrayDesktopTray"]
        Tray --> Icon["Icon(_create_icon)"]
        Icon --> Menu["Menu(MenuItem)"]
    end

    Menu -->|"_open_admin()"| Admin["DesktopController.open_admin()"]
    Menu -->|"_check_status()"| Status["DesktopController.status"]
    Menu -->|"_restart_server()"| Restart["DesktopController.restart_server()"]
    Menu -->|"_quit()"| Quit["DesktopController.quit()"]
```
Sources: `src/free_claude_code/cli/desktop_entrypoint.py:12-41`, `src/free_claude_code/cli/desktop_tray.py:13-55`.

## Packaged Assets and Icon Export

The desktop subsystem manages platform-specific native icon containers. The application embeds high-resolution artwork across multiple formats:
*   `.ico`: Windows application and shortcut container icons [src/free_claude_code/assets/app-icon.ico:1-2]().
*   `.icns`: macOS icon family bundle container format [src/free_claude_code/assets/app-icon.icns:1-2]().
*   `.png`: Raw 1024x1024 RGBA source container asset [src/free_claude_code/assets/app-icon.png:1-3]().

The `export_app_icon` utility allows installation scripts (`install.sh` / `install.ps1`) or CLI flags to stream these embedded binary resources to arbitrary filesystem destinations [src/free_claude_code/cli/desktop_entrypoint.py:16-18](), validated against container headers in test suites [tests/cli/test_desktop_assets.py:14-25]().

Sources: `src/free_claude_code/cli/desktop_entrypoint.py:16-18`, `src/free_claude_code/cli/desktop_assets.py:1-32`, `tests/cli/test_desktop_assets.py:14-38`.

## Native Folder Dialog (`native_folder_dialog.py`)

When configuring Code Sessions or binding workspace paths, FCC launches a platform-native folder picker subprocess via `src/free_claude_code/runtime/native_folder_dialog.py` [src/free_claude_code/runtime/native_folder_dialog.py:1-136]().

### Platform Implementation Strategies
*   **Windows (`_windows`)**: Invokes a hidden `tkinter.Tk` root with `filedialog.askdirectory`, ensuring DPI awareness is enabled prior to rendering dialog chrome [src/free_claude_code/runtime/native_folder_dialog.py:46-64]().
*   **macOS (`_macos`)**: Executes `/usr/bin/osascript` running an AppleScript snippet (`choose folder`) via `os.execv` to replace the helper process cleanly [src/free_claude_code/runtime/native_folder_dialog.py:66-70]().
*   **Linux (`_linux`)**: Searches for available desktop pickers (`zenity` or `kdialog`) via `shutil.which` and executes them using `os.execve` [src/free_claude_code/runtime/native_folder_dialog.py:72-88]().

**Native Folder Picker Architecture**
```mermaid
graph TD
    subgraph "Invocation Space"
        Main["native_folder_dialog.main()"] --> Init["_initial_directory()"]
        Init --> CheckPlatform{sys.platform}
    end

    subgraph "Platform Execution"
        CheckPlatform -- "win32" --> Win["_windows() -> tkinter.Tk"]
        CheckPlatform -- "darwin" --> Mac["_macos() -> os.execv(osascript)"]
        CheckPlatform -- "linux" --> Lin["_linux() -> os.execve(zenity/kdialog)"]
    end

    subgraph "Decoding Space"
        Win --> Decode["decode_result()"]
        Mac --> Decode
        Lin --> Decode
        Decode --> Output["JSON / POSIX Path Output"]
    end
```
Sources: `src/free_claude_code/runtime/native_folder_dialog.py:35-137`, `tests/runtime/test_native_folder_dialog.py:1-160`.

## Windows DPI Handling

To prevent blurry UI rendering and incorrect scaling on high-DPI Windows displays, the desktop and native dialog entrypoints invoke `enable_dpi_awareness()` from `src/free_claude_code/core/windows_dpi.py` [src/free_claude_code/cli/desktop_entrypoint.py:36](), [src/free_claude_code/runtime/native_folder_dialog.py:47]().

This function safely interacts with `user32.dll` via `ctypes` to set process-wide DPI awareness contexts (such as per-monitor awareness) on Windows hosts while remaining a no-op on macOS and Linux environments [tests/core/test_windows_dpi.py:7-18]().

Sources: `src/free_claude_code/cli/desktop_entrypoint.py:36`, `src/free_claude_code/runtime/native_folder_dialog.py:47`, `tests/core/test_windows_dpi.py:1-65`.

---

# Page: Admin UI & Runtime Management

# Admin UI & Runtime Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/conftest.py](e2e/conftest.py)
- [e2e/test_admin_apply.py](e2e/test_admin_apply.py)
- [e2e/test_admin_assets.py](e2e/test_admin_assets.py)
- [e2e/test_admin_integrations.py](e2e/test_admin_integrations.py)
- [e2e/test_progressive_startup.py](e2e/test_progressive_startup.py)
- [src/free_claude_code/api/admin_routes.py](src/free_claude_code/api/admin_routes.py)
- [src/free_claude_code/api/admin_static/admin.css](src/free_claude_code/api/admin_static/admin.css)
- [src/free_claude_code/api/admin_static/admin.js](src/free_claude_code/api/admin_static/admin.js)
- [src/free_claude_code/api/admin_static/index.html](src/free_claude_code/api/admin_static/index.html)
- [src/free_claude_code/api/ports.py](src/free_claude_code/api/ports.py)
- [src/free_claude_code/runtime/application.py](src/free_claude_code/runtime/application.py)
- [tests/api/test_admin.py](tests/api/test_admin.py)
- [tests/api/test_vscode_integration.py](tests/api/test_vscode_integration.py)
- [tests/config/test_config.py](tests/config/test_config.py)
- [tests/runtime/test_application_runtime.py](tests/runtime/test_application_runtime.py)

</details>



The Admin UI and Runtime Management layer provides a unified interface for configuring the Free Claude Code proxy and managing the lifecycle of its underlying provider resources, harnesses, code sessions, and persistent SQLite storage. It bridges the gap between static environment configuration and a dynamic, hot-reloadable runtime environment.

This is a parent page providing a high-level overview. For deep technical details, see the child pages:
- [Admin UI & API](#5.1)
- [ApplicationRuntime & Provider Generation Leases](#5.2)
- [Editor & Desktop Harness Integrations](#5.3)
- [Code Sessions & Codex App Server](#5.4)
- [SQLite Persistence & Migrations](#5.5)

---

## 5.1 Admin UI & API

The Admin UI is a local-only web interface accessible via `/admin`, `/admin/model_config`, `/admin/messaging`, and `/admin/integrations` [src/free_claude_code/api/admin_routes.py:111-118](). It provides a structured form interface built with `admin.js` [src/free_claude_code/api/admin_static/admin.js:1-25]() for editing settings defined in configuration manifests.

Security is strictly enforced via loopback-only middleware, rejecting non-local requests with `403 Forbidden` [src/free_claude_code/api/admin_routes.py:121-125](). The backend API routes (`/admin/api/*`) handle configuration application, provider status polling, connected account OAuth flows, and integration sync [src/free_claude_code/api/admin_routes.py:128-202]().

**Admin Configuration Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User in Admin UI"]
    end

    subgraph "Code Entity Space"
        UI["admin.js"]
        Routes["admin_routes.py"]
        AppRuntime["ApplicationRuntime"]
        Port["AdminRuntimePort"]
        EnvFile[".env"]
    end

    User -- "Clicks Apply" --> UI
    UI -- "POST /admin/api/config/apply" --> Routes
    Routes -- "apply_admin_config()" --> Port
    Port -- "ApplicationRuntime.apply_admin_config" --> AppRuntime
    AppRuntime -- "Writes Managed Config" --> EnvFile
```
*Sources: [src/free_claude_code/api/admin_static/admin.js:1-25](), [src/free_claude_code/api/admin_routes.py:128-151](), [src/free_claude_code/api/ports.py:20-28]()*, [src/free_claude_code/runtime/application.py:101-163]()*

For details, see [Admin UI & API](#5.1).

---

## 5.2 ApplicationRuntime & Provider Generation Leases

The runtime layer ensures the proxy remains stable even as its configuration changes. The `ApplicationRuntime` class [src/free_claude_code/runtime/application.py:101-163]() owns every process-lifetime resource, managing startup and shutdown ordering across messaging bridges, background synchronization tasks, and provider runtimes.

To prevent active request streams from breaking when a user changes configuration, `ProviderRuntimeManager` utilizes **generation leases**. Updates create a new generation while older generations remain active (draining) until all active request leases complete [src/free_claude_code/runtime/application.py:101-177]().

**Runtime Resource Ownership**
```mermaid
classDiagram
    class ApplicationRuntime {
        +ProviderRuntimeManager provider_manager
        +start()
        +close()
    }
    class ProviderRuntimeManager {
        +current_settings()
    }
    ApplicationRuntime *-- ProviderRuntimeManager
```
*Sources: [src/free_claude_code/runtime/application.py:101-145]()*, [e2e/conftest.py:46-51]()*

For details, see [ApplicationRuntime & Provider Generation Leases](#5.2).

---

## 5.3 Editor & Desktop Harness Integrations

The harnesses subsystem (`src/free_claude_code/harnesses/`) manages onboarding, configuration syncing, and integrations for external tools and editors [e2e/conftest.py:33-40](). This includes Claude Code onboarding, Claude VS Code extension sync, VS Code Chat configuration, Claude Desktop, JetBrains ACP, and `dsh` desktop/config files.

Background integration services automatically sync state with running IDE configurations and perform cleanups when integrations are uninstalled or disconnected via the Admin UI [src/free_claude_code/api/ports.py:35-86]().

*Sources: [e2e/conftest.py:33-40](), [src/free_claude_code/api/ports.py:35-86]()*

For details, see [Editor & Desktop Harness Integrations](#5.3).

---

## 5.4 Code Sessions & Codex App Server

The code sessions feature (`free_claude_code.application.code_sessions`) [src/free_claude_code/runtime/application.py:12-12]() provides dedicated runtime support for advanced coding sessions and agent loops. It integrates with `codex_app_server` and `codex_protocol` to power session controls inside the Admin UI (`code_sessions.js`, `session_ui.js`) [src/free_claude_code/api/admin_static/index.html:9-10]().

These sessions manage tool execution context, permission prompts, and token-usage accounting across local subprocess boundaries.

*Sources: [src/free_claude_code/runtime/application.py:12-12](), [src/free_claude_code/api/admin_static/index.html:9-10]()*

For details, see [Code Sessions & Codex App Server](#5.4).

---

## 5.5 SQLite Persistence & Migrations

Persistent storage for messaging trees, session metadata, and historical records is managed via SQLite databases located in the `.fcc` configuration layout (`runtime/sqlite_database.py`, `code_sessions_sqlite`) [src/free_claude_code/runtime/application.py:50-51](). 

The schema versioning and migration framework (`sqlite_migrations` packages v0001-v0003) ensures schema upgrades run deterministically on startup, alongside messaging import/export bridges and managed configuration path resolution [tests/config/test_config.py:31-35]().

*Sources: [tests/config/test_config.py:31-35](), [src/free_claude_code/runtime/application.py:50-51]()*

For details, see [SQLite Persistence & Migrations](#5.5).

---

# Page: Admin UI & API

# Admin UI & API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/conftest.py](e2e/conftest.py)
- [e2e/test_admin_assets.py](e2e/test_admin_assets.py)
- [e2e/test_admin_integrations.py](e2e/test_admin_integrations.py)
- [e2e/test_admin_vscode_chat.py](e2e/test_admin_vscode_chat.py)
- [src/free_claude_code/api/admin_routes.py](src/free_claude_code/api/admin_routes.py)
- [src/free_claude_code/api/admin_static/admin.css](src/free_claude_code/api/admin_static/admin.css)
- [src/free_claude_code/api/admin_static/admin.js](src/free_claude_code/api/admin_static/admin.js)
- [src/free_claude_code/api/admin_static/index.html](src/free_claude_code/api/admin_static/index.html)
- [src/free_claude_code/api/ports.py](src/free_claude_code/api/ports.py)
- [src/free_claude_code/runtime/application.py](src/free_claude_code/runtime/application.py)
- [src/free_claude_code/runtime/lifecycle.py](src/free_claude_code/runtime/lifecycle.py)
- [src/free_claude_code/runtime/messaging_service.py](src/free_claude_code/runtime/messaging_service.py)
- [tests/api/test_admin.py](tests/api/test_admin.py)
- [tests/api/test_runtime_safe_logging.py](tests/api/test_runtime_safe_logging.py)
- [tests/api/test_vscode_integration.py](tests/api/test_vscode_integration.py)
- [tests/config/test_config.py](tests/config/test_config.py)
- [tests/contracts/test_admin_provider_manifest.py](tests/contracts/test_admin_provider_manifest.py)
- [tests/runtime/test_config_transactions.py](tests/runtime/test_config_transactions.py)
- [tests/runtime/test_feature_lifecycle.py](tests/runtime/test_feature_lifecycle.py)

</details>



## Purpose & Scope

The Admin subsystem provides a local-only web interface and a supporting REST API for managing the server's configuration, monitoring provider status, running local-status and provider connectivity tests, handling connected-account login flows, and orchestrating integrations (such as VS Code Chat and Claude Code extensions). It is designed to allow hot-swapping configuration where possible without requiring a full process restart, while maintaining a strict security boundary that limits access to the loopback interface.

Sources: [`src/free_claude_code/api/admin_routes.py:1-76`](), [`src/free_claude_code/api/ports.py:20-111`]()

---

## Security Policy

The Admin UI and its associated API endpoints are strictly limited to the local machine and protected against cross-site request forgery and caching leaks.

*   **Loopback Enforcement**: The server checks request attributes via `require_loopback_admin` to ensure calls originate from a loopback address (`127.0.0.1`, `::1`, or `localhost`) [`src/free_claude_code/api/admin_routes.py:35-36`]().
*   **Origin Validation**: When applicable, the `Origin` header is inspected or CORS headers are populated specifically for loopback origins during polling reconnection [`src/free_claude_code/api/admin_routes.py:160-165`]().
*   **No-Cache Policy**: All admin responses and static assets enforce strict no-store policies or version-hashed asset paths to ensure sensitive credentials are never stored in browser caches [`tests/api/test_admin.py:40-63`]().

Sources: [`src/free_claude_code/api/admin_routes.py:35-36`](), [`src/free_claude_code/api/admin_routes.py:160-165`](), [`tests/api/test_admin.py:40-63`]()

---

## Admin API Endpoints & Routing

The API is served via a FastAPI `APIRouter` defined in `admin_routes.py` [src/free_claude_code/api/admin_routes.py:39](). It delegates business operations through `ApiServices` [`src/free_claude_code/api/ports.py:113-121`]() to the underlying `ApplicationRuntime` [`src/free_claude_code/runtime/application.py:101-153`]() and configuration persistence modules.

### Diagram: Natural Language Space to Code Entity Space — API Route Dispatch

```mermaid
graph TD
    Client["Browser UI (admin.js)"] -->|"GET /admin/api/config"| GetConfig["get_admin_config() in admin_routes.py"]
    Client -->|"POST /admin/api/config/apply"| ApplyConfig["apply_admin_config() in admin_routes.py"]
    Client -->|"GET /admin/api/status"| GetStatus["admin_status() in admin_routes.py"]
    Client -->|"POST /admin/api/providers/{id}/test"| TestProvider["test_provider() in admin_routes.py"]

    subgraph "API & Security Layer"
        GetConfig --> Security["require_loopback_admin()"]
        ApplyConfig --> Security
        GetStatus --> Security
        TestProvider --> Security
    end

    subgraph "Runtime & Services Layer"
        GetConfig --> Services["ApiServices.admin (AdminRuntimePort)"]
        ApplyConfig --> Services
        GetStatus --> Services
        TestProvider --> Services
        Services --> AppRuntime["ApplicationRuntime in runtime/application.py"]
    end
```

Sources: [`src/free_claude_code/api/admin_routes.py:128-195`](), [`src/free_claude_code/api/ports.py:20-111`](), [`src/free_claude_code/runtime/application.py:101-153`]()

---

## Configuration Manifest & Apply Flow

The Admin UI is metadata-driven. The server generates manifests and handles atomic writes to managed configuration files (`.env`).

### Field Specifications & Persistence
*   **Submission**: `admin.js` submits partial JSON values via `POST /admin/api/config/apply` wrapped in `AdminConfigPayload` [`src/free_claude_code/api/admin_routes.py:78-83`]().
*   **Filtering & Conflict Handling**: Values are filtered and applied through `services.admin.apply_admin_config()`. If a configuration conflict arises, a `ConfigConflictError` is mapped to an HTTP 409 status [`src/free_claude_code/api/admin_routes.py:143-151`]().
*   **Secret Masking**: Sensitive fields are masked with `MASKED_SECRET` (`********`) when returning configuration state to prevent credential leakage in the UI [tests/api/test_admin.py:108-110]().

Sources: [`src/free_claude_code/api/admin_routes.py:78-151`](), [`tests/api/test_admin.py:108-110`]()

---

## Status & Startup Polling

The Admin UI periodically polls `/admin/api/status` to track server health, startup progress, catalog revisions, and background integrations.

### Diagram: Natural Language Space to Code Entity Space — Startup Polling & Refresh

```mermaid
sequenceDiagram
    participant JS as "admin.js (refreshStartup)"
    participant Route as "admin_status() in admin_routes.py"
    participant Port as "AdminRuntimePort.admin_status()"
    participant Runtime as "ApplicationRuntime in runtime/application.py"

    loop Polling Interval (500ms when pending)
        JS->>Route: GET /admin/api/status
        Route->>Port: services.admin.admin_status()
        Port->>Runtime: Collect instance_id, startup, integrations
        Runtime-->>Port: JsonObject (status snapshot)
        Port-->>Route: JsonObject
        Route-->>JS: HTTP 200 JSON Response
        JS->>JS: renderStartup() & hydrateModelOptions()
    end
```

Sources: [`src/free_claude_code/api/admin_static/admin.js:152-194`](), [`src/free_claude_code/api/admin_routes.py:153-166`](), [`src/free_claude_code/runtime/application.py:101-153`]()

---

## Provider Testing & Local-Status Probes

The Admin API supports specialized endpoints for probing local LLM servers and running live connectivity tests against configured remote providers.

*   **Local Status Probes**: `/admin/api/providers/{provider_id}/local-status` inspects local providers (`lmstudio`, `llamacpp`, `ollama`) against predefined endpoints (`/models` or `/api/tags`) [`src/free_claude_code/api/admin_routes.py:68-76`](), [`src/free_claude_code/api/admin_routes.py:168-184`]().
*   **Remote Provider Testing**: `/admin/api/providers/{provider_id}/test` invokes `services.admin.test_provider(provider_id)` to validate connectivity and authentication tokens [`src/free_claude_code/api/admin_routes.py:186-194`](), [`src/free_claude_code/api/ports.py:89`]().

Sources: [`src/free_claude_code/api/admin_routes.py:68-76`](), [`src/free_claude_code/api/admin_routes.py:168-194`](), [`src/free_claude_code/api/ports.py:89`]()

---

## Connected Account Login Flows

OAuth and connected-account providers (such as OpenAI ChatGPT) utilize interactive login flows managed via dedicated sub-routes under `/admin/api/providers/{provider_id}/auth`.

*   **Status & Mode Selection**: `GET /admin/api/providers/{provider_id}/auth` queries connection state [`src/free_claude_code/api/admin_routes.py:196-202`](), while login initiation accepts a `ConnectedAccountLoginPayload` with selectable login modes [`src/free_claude_code/api/admin_routes.py:85-89`]().
*   **Lifecycle Control**: Endpoints exist for initiating login, canceling pending login attempts, and disconnecting accounts [`src/free_claude_code/api/ports.py:93-110`]() [`src/free_claude_code/api/admin_routes.py:196-202`]().

Sources: [`src/free_claude_code/api/admin_routes.py:85-89`](), [`src/free_claude_code/api/admin_routes.py:196-202`](), [`src/free_claude_code/api/ports.py:93-110`]()

---

## Static Asset Versioning & Caching

Static assets (CSS, JS, SVG icons) served by the admin router are protected by strict version checking against the package version [`src/free_claude_code/core/version.py`]().

*   **Asset Whitelisting**: `_ADMIN_ASSET_FILENAMES` maintains an explicit set of permissible static files (including `admin.css`, `admin.js`, and provider logos) [`src/free_claude_code/api/admin_routes.py:50-67`]().
*   **Version Validation**: Requests to `/admin/assets/{version}/{filename}` verify that `{version}` matches `package_version()` exactly, returning HTTP 404 otherwise [`src/free_claude_code/api/admin_routes.py:120-126`]().

Sources: [`src/free_claude_code/api/admin_routes.py:44-67`](), [`src/free_claude_code/api/admin_routes.py:120-126`]()

---

## Admin View Model (`admin.js`)

The frontend application state is controlled by `admin.js` via a centralized `state` object and view group definitions.

*   **View Navigation**: The UI supports multiple tabbed views (`providers`, `model_config`, `messaging`, `integrations`, `code`) managed via URL paths and view group containers [`src/free_claude_code/api/admin_static/admin.js:29-69`]().
*   **Polling & State Synchronization**: `refreshStartup()` manages background polling cancellation on visibility change and dynamic hydration of model options and integration statuses [`src/free_claude_code/api/admin_static/admin.js:152-201`]().

Sources: [`src/free_claude_code/api/admin_static/admin.js:29-69`](), [`src/free_claude_code/api/admin_static/admin.js:152-201`]()

---

# Page: ApplicationRuntime & Provider Generation Leases

# ApplicationRuntime & Provider Generation Leases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/test_admin_apply.py](e2e/test_admin_apply.py)
- [e2e/test_admin_providers.py](e2e/test_admin_providers.py)
- [e2e/test_admin_vscode_chat.py](e2e/test_admin_vscode_chat.py)
- [e2e/test_progressive_startup.py](e2e/test_progressive_startup.py)
- [src/free_claude_code/providers/runtime/discovery.py](src/free_claude_code/providers/runtime/discovery.py)
- [src/free_claude_code/runtime/diagnostics.py](src/free_claude_code/runtime/diagnostics.py)
- [src/free_claude_code/runtime/lifecycle.py](src/free_claude_code/runtime/lifecycle.py)
- [src/free_claude_code/runtime/messaging_service.py](src/free_claude_code/runtime/messaging_service.py)
- [src/free_claude_code/runtime/provider_manager.py](src/free_claude_code/runtime/provider_manager.py)
- [tests/api/test_runtime_safe_logging.py](tests/api/test_runtime_safe_logging.py)
- [tests/cli/test_doctor.py](tests/cli/test_doctor.py)
- [tests/providers/test_model_discovery.py](tests/providers/test_model_discovery.py)
- [tests/runtime/test_application_runtime.py](tests/runtime/test_application_runtime.py)
- [tests/runtime/test_config_transactions.py](tests/runtime/test_config_transactions.py)
- [tests/runtime/test_feature_lifecycle.py](tests/runtime/test_feature_lifecycle.py)
- [tests/runtime/test_provider_manager.py](tests/runtime/test_provider_manager.py)

</details>



The Free Claude Code proxy utilizes a sophisticated runtime management system designed to support hot-reloading of configuration without interrupting active long-running requests (like streaming LLM responses). This is achieved through the `ApplicationRuntime` orchestration (`[src/free_claude_code/runtime/application.py]()...`) and a "generation lease" mechanism managed by the `ProviderRuntimeManager` (`[src/free_claude_code/runtime/provider_manager.py]()...`).

---

## ApplicationRuntime Startup/Shutdown Ordering

The `ApplicationRuntime` class acts as the single owner for every process-lifetime resource used by a server instance `[src/free_claude_code/runtime/application.py]()...`. It orchestrates the startup and shutdown sequences for all major subsystems, including providers, messaging platforms, and CLI session managers.

### Startup and Shutdown Flow

The startup sequence is designed to ensure the system is ready to serve requests immediately upon completion, particularly regarding model discovery:
1. **Cache Warming**: Calls `warm_referenced_model_cache()` to synchronously fetch metadata for models explicitly routed in the configuration `[src/free_claude_code/runtime/application.py]()...`.
2. **Background Refresh**: Starts a non-blocking refresh of all other supported providers `[src/free_claude_code/runtime/application.py]()...`.
3. **Messaging Bridge**: Initializes Discord/Telegram components if configured `[src/free_claude_code/runtime/application.py]()...`.
4. **Logging**: Reports the local Admin UI URL to the system logs `[src/free_claude_code/runtime/application.py]()...`.

The shutdown sequence uses a "best effort" approach via `lifecycle.py` helpers (`[src/free_claude_code/runtime/lifecycle.py]()...`), ensuring that a failure in one step (e.g., a hanging messaging bridge) does not prevent the cleanup of others `[src/free_claude_code/runtime/application.py]()...`.

### Application Lifecycle Orchestration Diagram

```mermaid
graph TD
    subgraph "ApplicationRuntime [src/free_claude_code/runtime/application.py]"
        Start["start()"]
        Close["close()"]
        ApplyConfig["apply_admin_config()"]
    end

    subgraph "Provider Management [src/free_claude_code/runtime/provider_manager.py]"
        PRM["ProviderRuntimeManager"]
        Acquire["acquire() -> ProviderGenerationLease"]
        Warm["warm_referenced_model_cache()"]
    end

    subgraph "Messaging Subsystem"
        MF["messaging_platform_factory"]
        MR["MessagingRuntime"]
    end

    Start --> Warm
    Start --> MF
    MF --> MR
    MR -->|"start()"| MR
    
    ApplyConfig -->|"prepared.pending_fields"| Restart["request_restart()"]
    ApplyConfig -->|"hot-apply"| PRM
    
    Close -->|"quiesce()"| MR
    Close -->|"close()"| PRM
    Close -->|"close()"| Transcriber["Transcriber"]
```
*Figure 1: Application Lifecycle Orchestration mapping natural subsystems to runtime entities.*

Sources: `[src/free_claude_code/runtime/application.py]()...`, `[src/free_claude_code/runtime/provider_manager.py]()...`

---

## ProviderRuntimeManager & Generation Leases

To handle configuration changes without dropping active streams, the system implements **Generation Leases**. Instead of a single global provider state, the `ProviderRuntimeManager` maintains a "Current Generation" (`_ProviderGeneration`) and a set of "Retired Generations" `[src/free_claude_code/runtime/provider_manager.py]()...`.

### The Lease Mechanism

1. **Acquisition**: When a new request (e.g., `/v1/messages`) arrives, the API calls `acquire()` on the `ProviderRuntimeManager` `[src/free_claude_code/runtime/provider_manager.py]()...`. This returns a `ProviderGenerationLease` tied to the *current* generation.
2. **Reference Counting**: The lease increments an `active_leases` counter on the generation `[src/free_claude_code/runtime/provider_manager.py]()...`.
3. **Isolation**: Even if the configuration changes and a new generation is created, the active request continues to use its leased generation until the stream completes.
4. **Release**: When the request finishes, the lease is released via `release()`, decrementing the counter and triggering cleanup if retired `[src/free_claude_code/runtime/provider_manager.py]()...`.

### Provider Generation & Lease Flow

```mermaid
sequenceDiagram
    participant API as "API Handler"
    participant PRM as "ProviderRuntimeManager"
    participant G1 as "_ProviderGeneration (ID: 1)"
    participant G2 as "_ProviderGeneration (ID: 2)"

    API->>PRM: acquire()
    PRM->>G1: Increment active_leases (1)
    PRM-->>API: ProviderGenerationLease(G1)

    Note over PRM: Admin updates Config (Hot-Apply)
    PRM->>G1: Mark retired = True
    PRM->>G2: Create New Generation (ID: 2)
    
    API->>PRM: acquire() (New Request)
    PRM->>G2: Increment active_leases (1)
    PRM-->>API: ProviderGenerationLease(G2)

    API->>G1: release() (Old Request Finishes)
    G1->>G1: active_leases (0)
    G1->>PRM: _release()
    PRM->>G1: cleanup() & Delete
```
*Figure 2: Sequence of generation leases and hot-apply replacement.*

Sources: `[src/free_claude_code/runtime/provider_manager.py]()...`

---

## Hot-Apply vs. Restart-Required Fields & Config Transactions

The `ApplicationRuntime` distinguishes between settings that can be applied instantly (hot-apply) and those that require a full process restart (`[src/free_claude_code/runtime/application.py]()...`).

| Update Type | Mechanism | Key Fields |
| :--- | :--- | :--- |
| **Hot-Apply** | `ProviderRuntimeManager.replace()` creates a new `_ProviderGeneration`. Active leases continue on the old one. | `MODEL_FABLE`, `API_KEY`, `BASE_URL`, `REASONING_POLICY`. |
| **Restart-Required** | `ServerSupervisor` triggers a full process recycle via the `_restart_callback`. | `HOST`, `PORT`, `MESSAGING_PLATFORM`, `LOG_LEVEL`. |

### Implementation Details

* **`prepare_admin_update`**: Analyzes incoming configuration changes and identifies pending fields that cannot be hot-applied `[src/free_claude_code/runtime/application.py]()...`.
* **`_commit_admin_update`**: If only hot-appliable fields are changed, it executes a config transaction by calling `provider_manager.replace()` `[src/free_claude_code/runtime/application.py]()...`.
* **`_ProviderGeneration`**: An internal dataclass that tracks `generation_id`, the specific `Settings` instance, and an `asyncio.Event` named `drained` that fires when `active_leases` hits zero `[src/free_claude_code/runtime/provider_manager.py]()...`.

Sources: `[src/free_claude_code/runtime/application.py]()...`, `[src/free_claude_code/runtime/provider_manager.py]()...`, `[tests/runtime/test_config_transactions.py]()...`

---

## Progressive Startup & Model Discovery

The `ProviderRuntimeManager` manages the `ProviderModelCache`, which is decoupled from specific generations to allow model lists to persist across configuration tweaks `[src/free_claude_code/providers/runtime/discovery.py]()...`.

* **`ProviderModelDiscovery`**: Responsible for querying upstream providers (e.g., NVIDIA NIM, OpenRouter) for available models with robust error classification `[src/free_claude_code/providers/runtime/discovery.py]()...`.
* **`warm_referenced_model_cache`**: A synchronous startup step ensuring models defined in primary configuration are verified before accepting traffic `[src/free_claude_code/runtime/provider_manager.py]()...`.
* **`ModelCatalogPublisher`**: An optional protocol enabling the runtime to push updated model lists to the Admin UI `[src/free_claude_code/runtime/provider_manager.py]()...`.

Sources: `[src/free_claude_code/runtime/provider_manager.py]()...`, `[src/free_claude_code/providers/runtime/discovery.py]()...`, `[e2e/test_progressive_startup.py]()...`

---

## Lifecycle & Feature Services Integration

ApplicationRuntime coordinates background services alongside the proxy lifecycle:
* **Messaging Runtime**: Managed via `_messaging_service` (`[src/free_claude_code/runtime/messaging_service.py]()...`), supporting graceful quiescing (`quiesce()`) and closure.
* **Transcribers & Background Tasks**: Integrated via best-effort wrappers (`[src/free_claude_code/runtime/lifecycle.py]()...`) with safe default logging to protect sensitive runtime credentials (`[tests/api/test_runtime_safe_logging.py]()...`).

Sources: `[src/free_claude_code/runtime/application.py]()...`, `[src/free_claude_code/runtime/lifecycle.py]()...`, `[tests/api/test_runtime_safe_logging.py]()...`

---

# Page: Editor & Desktop Harness Integrations

# Editor & Desktop Harness Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/test_admin_status_independence.py](e2e/test_admin_status_independence.py)
- [e2e/thread_diagnostics.py](e2e/thread_diagnostics.py)
- [smoke/installers/test_uninstallers.py](smoke/installers/test_uninstallers.py)
- [smoke/lib/dsh_provider.py](smoke/lib/dsh_provider.py)
- [smoke/product/test_dsh_desktop_live.py](smoke/product/test_dsh_desktop_live.py)
- [src/free_claude_code/api/handlers/gemini.py](src/free_claude_code/api/handlers/gemini.py)
- [src/free_claude_code/cli/doctor.py](src/free_claude_code/cli/doctor.py)
- [src/free_claude_code/core/async_tasks.py](src/free_claude_code/core/async_tasks.py)
- [src/free_claude_code/harnesses/claude_desktop_integration.py](src/free_claude_code/harnesses/claude_desktop_integration.py)
- [src/free_claude_code/harnesses/claude_integration.py](src/free_claude_code/harnesses/claude_integration.py)
- [src/free_claude_code/harnesses/codex.py](src/free_claude_code/harnesses/codex.py)
- [src/free_claude_code/harnesses/codex_integration.py](src/free_claude_code/harnesses/codex_integration.py)
- [src/free_claude_code/harnesses/dsh_config.py](src/free_claude_code/harnesses/dsh_config.py)
- [src/free_claude_code/harnesses/dsh_desktop_integration.py](src/free_claude_code/harnesses/dsh_desktop_integration.py)
- [src/free_claude_code/harnesses/dsh_files.py](src/free_claude_code/harnesses/dsh_files.py)
- [src/free_claude_code/harnesses/integration_cleanup.py](src/free_claude_code/harnesses/integration_cleanup.py)
- [src/free_claude_code/runtime/integration_service.py](src/free_claude_code/runtime/integration_service.py)
- [tests/api/test_claude_desktop_integration.py](tests/api/test_claude_desktop_integration.py)
- [tests/api/test_codex_integration_routes.py](tests/api/test_codex_integration_routes.py)
- [tests/api/test_integration_status_independence.py](tests/api/test_integration_status_independence.py)
- [tests/cli/test_codex_launcher.py](tests/cli/test_codex_launcher.py)
- [tests/harnesses/test_claude_desktop_integration.py](tests/harnesses/test_claude_desktop_integration.py)
- [tests/harnesses/test_codex_integration.py](tests/harnesses/test_codex_integration.py)
- [tests/harnesses/test_dsh_desktop_integration.py](tests/harnesses/test_dsh_desktop_integration.py)
- [tests/harnesses/test_integration_cleanup.py](tests/harnesses/test_integration_cleanup.py)
- [tests/runtime/test_integration_startup.py](tests/runtime/test_integration_startup.py)
- [tests/runtime/test_integration_status_concurrency.py](tests/runtime/test_integration_status_concurrency.py)
- [tests/runtime/test_local_model_discovery.py](tests/runtime/test_local_model_discovery.py)
- [tests/runtime/test_vscode_chat_sync.py](tests/runtime/test_vscode_chat_sync.py)

</details>



## Purpose and Scope

The editor and desktop harness integration subsystem (`src/free_claude_code/harnesses/`) bridges Free Claude Code (FCC) with external development environments, AI coding assistants, and desktop applications. It provides automated detection, configuration, synchronization, and safe teardown for tools such as Claude Code, VS Code, Claude Desktop, JetBrains IDEs (via ACP), Codex, and DSH desktop. Background coordination is managed by `IntegrationService`, ensuring configuration changes and model catalog updates are propagated asynchronously without blocking the main FastAPI proxy runtime.

---

## 1. Integration Service & Background Synchronization

Background synchronization of editor harnesses is orchestrated by `IntegrationService` (`[src/free_claude_code/runtime/integration_service.py:59-112]()`). It maintains individual state tracks (`_IntegrationUpdate`) for each harness, leveraging asynchronous read-write locks (`AsyncReadWriteLock`) to prevent race conditions during concurrent file modifications or administrative status queries.

```mermaid
graph TD
    subgraph "Application Runtime Space"
        ApplicationRuntime["ApplicationRuntime"] --> IntegrationService["IntegrationService\n[src/free_claude_code/runtime/integration_service.py:59]"]
        ProviderRuntimeManager["ProviderRuntimeManager"] -->|Model Catalog Update| IntegrationService
    end
    subgraph "Integration Workers"
        IntegrationService --> ClaudeUpdate["_IntegrationUpdate\n(_claude_update)"]
        IntegrationService --> VSCodeUpdate["_IntegrationUpdate\n(_vscode_update)"]
        IntegrationService --> DesktopUpdate["_IntegrationUpdate\n(_desktop_update)"]
        IntegrationService --> CodexUpdate["_IntegrationUpdate\n(_codex_update)"]
        IntegrationService --> JetBrainsUpdate["_IntegrationUpdate\n(_jetbrains_update)"]
        IntegrationService --> DshUpdate["_IntegrationUpdate\n(_dsh_update)"]
    end
    subgraph "Harness Target Files"
        ClaudeUpdate --> ClaudeSettings["settings.json"]
        VSCodeUpdate --> ChatModels["chatLanguageModels.json"]
        DesktopUpdate --> DesktopLib["Claude-3p Library"]
        CodexUpdate --> CodexConfig["config.toml"]
        JetBrainsUpdate --> JetBrainsACP["acp.json"]
        DshUpdate --> DshProfiles["cordis.patch.yml"]
    end
```

Sources: `[src/free_claude_code/runtime/integration_service.py:42-112]()`

---

## 2. Supported Harness Integrations

### Claude Code and VS Code (`claude_integration.py`, `claude_onboarding.py`)
The `claude_integration` module manages standard global Claude Code environment variables inside VS Code user settings (`[src/free_claude_code/harnesses/claude_integration.py:18-30]()`). It injects `ANTHROPIC_BASE_URL`, `ANTHROPIC_AUTH_TOKEN`, and `CLAUDE_CODE_ENABLE_GATEWAY_MODEL_DISCOVERY=1` into `claudeCode.environmentVariables` while asserting `claudeCode.disableLoginPrompt` is `True` (`[src/free_claude_code/harnesses/claude_integration.py:63-74]()`). 

During startup, global onboarding state files (`claude_onboarding.state_path()`) are inspected to ensure user onboarding flags are preserved without forcing re-authentication (`[tests/runtime/test_integration_startup.py:170-182]()`).

Sources: `[src/free_claude_code/harnesses/claude_integration.py:1-175]`, `[tests/runtime/test_integration_startup.py:140-182]()`

### VS Code Chat Sync (`vscode_chat_integration.py`)
VS Code Chat integration synchronizes available model definitions from FCC's provider catalog directly into VS Code's chat language model registration paths (`[tests/runtime/test_vscode_chat_sync.py:75-92]()`). When the provider catalog changes (`catalog_changed()`), `IntegrationService` schedules an asynchronous drain task that writes updated model lists, endpoint URLs, and request headers (such as `x-api-key`) into the target JSON configuration file (`[src/free_claude_code/runtime/integration_service.py:141-170]()`).

Sources: `[src/free_claude_code/runtime/integration_service.py:127-170]`, `[tests/runtime/test_vscode_chat_sync.py:75-126]()`

### Claude Desktop Integration (`claude_desktop_integration.py`)
Claude Desktop management handles platform-specific configuration directories (`config_root()`), enforcing unmanaged status checks to respect enterprise administrative policies (`[src/free_claude_code/harnesses/claude_desktop_integration.py:42-112]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Claude Desktop App"] -->|"Reads Configuration Library"| B["Config Library JSON"]
        B -->|"Target API Gateway"| C["FCC FastAPI Proxy Server"]
    end
    subgraph "Code Entity Space"
        DesktopModule["claude_desktop_integration.py"] -->|"config_root()"| ConfigDir["App Support / Claude-3p"]
        ConfigDir --> ProfileFile["configLibrary/{FCC_ID}.json"]
        ConfigDir --> MetaFile["configLibrary/_meta.json"]
        ConfigDir --> ModeFile["claude_desktop_config.json"]
        ProfileFile -->|"InferenceGatewayBaseUrl"| ProxyServer["free_claude_code.api.app"]
    end
```

`_Library` dataclass instances manage isolation of profile files, metadata applied IDs, and deployment modes (`3p`), ensuring graceful error-handling on Windows pending migrations (`[src/free_claude_code/harnesses/claude_desktop_integration.py:34-77]`, `[147-186]()`).

Sources: `[src/free_claude_code/harnesses/claude_desktop_integration.py:1-209]()`, `[tests/harnesses/test_claude_desktop_integration.py:20-76]()`

### JetBrains ACP Integration (`jetbrains_acp_integration.py`)
JetBrains Assistant Client Protocol (ACP) integration targets local JetBrains IDE configurations (`jetbrains_acp_integration.registry_path()`, `config_path()`), registering FCC as an agent server with customized environment variables (`[tests/runtime/test_integration_startup.py:88-128]()`). Startup routines verify binary versions via `subprocess.run` and automatically update auth tokens and base URLs upon proxy restarts.

Sources: `[tests/runtime/test_integration_startup.py:88-128]()`

### Codex Integration (`codex_integration.py`, `codex.py`)
Codex integration updates TOML-formatted configuration files (`config.toml`) for OpenAI Codex-based harnesses (`[tests/harnesses/test_codex_integration.py:18-43]()`). It injects provider blocks under `model_providers.fcc`, setting the wire API to responses (`responses`), configuring stream idle timeouts, and registering `fcc-codex` for credential management (`[tests/harnesses/test_codex_integration.py:25-35]()`).

Sources: `[tests/harnesses/test_codex_integration.py:1-123]()`

### DSH Desktop & Configuration Files (`dsh_desktop_integration.py`, `dsh_config.py`, `dsh_files.py`)
DSH configuration helpers write YAML-based patch files (`cordis.patch.yml`) and manage credential references (`.credentials.yaml`) for desktop workflow orchestration (`[src/free_claude_code/harnesses/integration_cleanup.py:84-92]()`). Background workers automatically trigger DSH refetches when model catalogs change (`[src/free_claude_code/runtime/integration_service.py:171-182]()`).

Sources: `[src/free_claude_code/harnesses/integration_cleanup.py:84-149]`, `[src/free_claude_code/runtime/integration_service.py:171-182]()`

---

## 3. Integration Cleanup on Uninstall

When uninstalling FCC or running diagnostic cleanups, `disconnect_integrations()` from `[src/free_claude_code/harnesses/integration_cleanup.py:86-150]()` iterates over all registered harnesses to revert environment insertions, configuration modifications, and desktop profiles safely without requiring a running proxy server.

```mermaid
graph TD
    Start["disconnect_integrations()"] --> ReadEnv["_connection_settings(paths.env)"]
    ReadEnv --> Op1["Antigravity CLI Cleanup"]
    Op1 --> Op2["Claude Code in VS Code"]
    Op2 --> Op3["VS Code Chat Sync"]
    Op3 --> Op4["Codex TOML Reset"]
    Op4 --> Op5["JetBrains ACP Removal"]
    Op5 --> Op6["Claude Desktop Library Purge"]
    Op6 --> Op7["DSH Desktop Profile Deletion"]
    Op7 --> End["Safe Uninstallation Ready"]
```

Each cleanup step is wrapped in exception handlers (`IntegrationCleanupError`) to ensure that failures in a single harness do not corrupt unrelated user settings or prevent manual retries (`[src/free_claude_code/harnesses/integration_cleanup.py:86-159]()`).

Sources: `[src/free_claude_code/harnesses/integration_cleanup.py:1-160]`, `[tests/harnesses/test_integration_cleanup.py:54-137]()`

---

# Page: Code Sessions & Codex App Server

# Code Sessions & Codex App Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/test_code_sessions.py](e2e/test_code_sessions.py)
- [smoke/product/test_codex_modes_product_live.py](smoke/product/test_codex_modes_product_live.py)
- [src/free_claude_code/api/admin_static/code_sessions.js](src/free_claude_code/api/admin_static/code_sessions.js)
- [src/free_claude_code/api/admin_static/session_layout.css](src/free_claude_code/api/admin_static/session_layout.css)
- [src/free_claude_code/api/admin_static/session_ui.js](src/free_claude_code/api/admin_static/session_ui.js)
- [src/free_claude_code/application/code_sessions/models.py](src/free_claude_code/application/code_sessions/models.py)
- [src/free_claude_code/application/code_sessions/ports.py](src/free_claude_code/application/code_sessions/ports.py)
- [src/free_claude_code/application/code_sessions/service.py](src/free_claude_code/application/code_sessions/service.py)
- [src/free_claude_code/config/paths.py](src/free_claude_code/config/paths.py)
- [src/free_claude_code/runtime/bootstrap.py](src/free_claude_code/runtime/bootstrap.py)
- [src/free_claude_code/runtime/codex_app_server.py](src/free_claude_code/runtime/codex_app_server.py)
- [src/free_claude_code/runtime/codex_protocol.py](src/free_claude_code/runtime/codex_protocol.py)
- [src/free_claude_code/runtime/sqlite_migrations/v0001_code_schema.py](src/free_claude_code/runtime/sqlite_migrations/v0001_code_schema.py)
- [src/free_claude_code/runtime/sqlite_migrations/v0002_code_permissions.py](src/free_claude_code/runtime/sqlite_migrations/v0002_code_permissions.py)
- [src/free_claude_code/runtime/sqlite_migrations/v0003_code_context_usage.py](src/free_claude_code/runtime/sqlite_migrations/v0003_code_context_usage.py)
- [tests/api/support.py](tests/api/support.py)
- [tests/api/test_code_sessions_routes.py](tests/api/test_code_sessions_routes.py)
- [tests/application/test_code_sessions.py](tests/application/test_code_sessions.py)
- [tests/code_sessions_support.py](tests/code_sessions_support.py)
- [tests/contracts/test_codex_smoke_storage.py](tests/contracts/test_codex_smoke_storage.py)
- [tests/runtime/test_codex_app_server.py](tests/runtime/test_codex_app_server.py)
- [tests/runtime/test_codex_catalog.py](tests/runtime/test_codex_catalog.py)
- [tests/runtime/test_codex_protocol.py](tests/runtime/test_codex_protocol.py)

</details>



## Overview

The code sessions subsystem provides server-owned interactive coding conversations independent of HTTP requests or browser tab lifetimes. It bridges the Free Claude Code proxy infrastructure with standalone coding agent binaries (specifically Codex app-server processes) through bidirectional stdio JSONL protocols. 

The architecture is divided into the following primary components:
- **Application Layer (`application/code_sessions/`)**: Manages session state, turns, store access, and harness event distribution [src/free_claude_code/application/code_sessions/service.py:1-120]().
- **Runtime Harness (`runtime/codex_app_server.py`, `runtime/codex_protocol.py`, `runtime/codex_catalog.py`)**: Spawns and manages Codex subprocesses, translates JSONL notifications into harness-neutral `HarnessEvent` structs, and projects the application model catalog [src/free_claude_code/runtime/codex_app_server.py:1-60](), [src/free_claude_code/runtime/codex_protocol.py:1-20](), [src/free_claude_code/runtime/codex_catalog.py:1-30]().
- **Admin UI & Frontend (`api/admin_static/code_sessions.js`, `api/admin_static/session_ui.js`)**: Implements the reactive browser interface, model comboboxes, and session transcription rendering [src/free_claude_code/api/admin_static/code_sessions.js:1-65](), [src/free_claude_code/api/admin_static/session_ui.js:1-50]().

Sources: [src/free_claude_code/application/code_sessions/service.py:1-120](), [src/free_claude_code/runtime/codex_app_server.py:1-60](), [src/free_claude_code/runtime/codex_protocol.py:1-20](), [src/free_claude_code/runtime/codex_catalog.py:1-30](), [src/free_claude_code/api/admin_static/code_sessions.js:1-65](), [src/free_claude_code/api/admin_static/session_ui.js:1-50]()

---

## Application Layer: `CodeService`, Models, and Ports

The `CodeService` class (`[src/free_claude_code/application/code_sessions/service.py:80-110]()`) coordinates storage, execution runtime gates, and active session ownership. It relies on abstract ports defined in `[src/free_claude_code/application/code_sessions/ports.py]()` (`CodeStore`, `HarnessConnection`, `HarnessFactory`, `HarnessSelection`) to decouple business logic from SQLite storage and Codex subprocess wrappers.

### Core Data Models
- `CodeSession`: Represents session configuration, working directory (`cwd`), selected model, reasoning effort, mode (`config`, `ask`, `auto_review`, `full_access`), native thread reference, and token usage metrics [src/free_claude_code/application/code_sessions/models.py:26-44]().
- `CodeRun`: Represents an individual execution turn submitted by a user, tracking submission state, turn ID, and completion status [src/free_claude_code/application/code_sessions/models.py:46-62]().
- `CodeItem`: Represents granular output items within a turn (text, reasoning, tool calls, file changes) [src/free_claude_code/application/code_sessions/models.py:64-77]().
- `CodePrompt`: Captures interactive approval or form elicitation prompts issued by the coding agent [src/free_claude_code/application/code_sessions/models.py:79-94]().

### Bridge Diagram: Application Layer Entities
```mermaid
graph TD
    sub54_NL_UserSession["User Coding Session"] --> sub54_CodeSession["CodeSession model in src/free_claude_code/application/code_sessions/models.py:26"]
    sub54_NL_ExecutionTurn["Execution Turn"] --> sub54_CodeRun["CodeRun model in src/free_claude_code/application/code_sessions/models.py:46"]
    sub54_NL_OutputItem["Granular Output Item"] --> sub54_CodeItem["CodeItem model in src/free_claude_code/application/code_sessions/models.py:64"]
    sub54_NL_InteractivePrompt["Agent Prompt/Approval"] --> sub54_CodePrompt["CodePrompt model in src/free_claude_code/application/code_sessions/models.py:79"]
    sub54_CodeSession --> sub54_CodeService["CodeService in src/free_claude_code/application/code_sessions/service.py:80"]
    sub54_CodeRun --> sub54_CodeService
    sub54_CodeItem --> sub54_CodeService
    sub54_CodePrompt --> sub54_CodeService
```
Sources: [src/free_claude_code/application/code_sessions/service.py:80-110](), [src/free_claude_code/application/code_sessions/models.py:26-94]()

---

## Runtime Harness: `CodexAppServer`, `CodexProtocol`, and Codex Catalog

The runtime component manages external Codex binary subprocesses communicating over bidirectional JSONL stdio pipes (`[src/free_claude_code/runtime/codex_app_server.py:50-90]()`).

### `CodexAppServer` Lifecycle
1. **Initialization**: Spawns the subprocess via `asyncio.create_subprocess_exec`, registering its PID in the process registry (`[src/free_claude_code/runtime/codex_app_server.py:91-105]()`). Sends an initial `initialize` JSON-RPC handshake message (`[src/free_claude_code/runtime/codex_app_server.py:112-126]()`).
2. **Thread Management**: Creates or resumes threads via `thread/start` and `thread/resume` methods (`[src/free_claude_code/runtime/codex_app_server.py:138-154]()`).
3. **Turn Execution**: Starts turns via `turn/start`, dispatching asynchronous events to the event sink (`[src/free_claude_code/runtime/codex_app_server.py:173-182]`).

### Protocol Translation
`CodexProtocol` (`[src/free_claude_code/runtime/codex_protocol.py:46-78]()`) processes incoming notification JSON structures. It translates methods such as `thread/tokenUsage/updated`, `turn/started`, `item/agentMessage/delta`, and `serverRequest/resolved` into normalized `HarnessEvent` dataclass instances.

### Codex Model Catalog Publisher
`CodexModelCatalogPublisher` (`[src/free_claude_code/runtime/codex_catalog.py:20-30]()` - see also `[tests/runtime/test_codex_catalog.py:20-25]()`) projects the application's available provider models into a format consumable by the Codex configuration manifest.

### Bridge Diagram: Runtime Architecture
```mermaid
graph TD
    sub54_NL_Subprocess["Codex Subprocess Binary"] --> sub54_CodexAppServer["CodexAppServer in src/free_claude_code/runtime/codex_app_server.py:50"]
    sub54_NL_JsonProtocol["JSONL Stdio Messages"] --> sub54_CodexProtocol["CodexProtocol in src/free_claude_code/runtime/codex_protocol.py:46"]
    sub54_NL_ModelCatalog["Model Catalog Snapshot"] --> sub54_CodexPublisher["CodexModelCatalogPublisher in src/free_claude_code/runtime/codex_catalog.py:20"]
    sub54_CodexAppServer --> sub54_CodexProtocol
    sub54_CodexPublisher --> sub54_CodexAppServer
```
Sources: [src/free_claude_code/runtime/codex_app_server.py:50-182](), [src/free_claude_code/runtime/codex_protocol.py:46-78](), [src/free_claude_code/runtime/codex_catalog.py:20-30](), [tests/runtime/test_codex_catalog.py:20-25]()

---

## Admin UI & Frontend View Models

The admin web interface provides the user-facing workspace for interacting with code sessions.

- `src/free_claude_code/api/admin_static/code_sessions.js`: Acts as the main view model (`[src/free_claude_code/api/admin_static/code_sessions.js:1-65]()`). It manages session synchronization, active stream parsing, draft persistence via `sessionStorage` (`[src/free_claude_code/api/admin_static/code_sessions.js:71-84]()`), and context usage computations (`[src/free_claude_code/api/admin_static/code_sessions.js:130-157]()`).
- `src/free_claude_code/api/admin_static/session_ui.js`: Provides low-level DOM builders for session headers, model comboboxes, control inputs, and transcript messages (`[src/free_claude_code/api/admin_static/session_ui.js:1-50]()`).

Sources: [src/free_claude_code/api/admin_static/code_sessions.js:1-157](), [src/free_claude_code/api/admin_static/session_ui.js:1-50]()

---

## Permission and Context-Usage Flows

### Context Usage Flow
1. The Codex app-server emits `thread/tokenUsage/updated` notifications during turns (`[src/free_claude_code/runtime/codex_protocol.py:60-78]()`).
2. `CodexProtocol` parses total tokens used and packages them into a `HarnessEvent` with kind `"context_usage"` (`[src/free_claude_code/runtime/codex_protocol.py:72-78]()`).
3. `CodeService` records the token usage updates onto the session state.
4. The frontend renders the token count and compares it against the active model's maximum context window retrieved from the model catalog (`[src/free_claude_code/api/admin_static/code_sessions.js:130-157]()`).

### Permission & Approval Flow
1. Agent interactions triggering sensitive actions emit review requests such as `item/autoApprovalReview/started` (`[src/free_claude_code/runtime/codex_protocol.py:128-159]()`).
2. `CodeService` creates a `CodePrompt` record corresponding to the review or tool approval form (`[src/free_claude_code/application/code_sessions/models.py:79-94]()`).
3. The Admin UI renders the interactive prompt, allowing the user to accept, deny, or configure permissions. Responses are submitted back to the service via API endpoints (`[src/free_claude_code/api/admin_static/code_sessions.js:199-207]()`).

Sources: [src/free_claude_code/runtime/codex_protocol.py:60-159](), [src/free_claude_code/application/code_sessions/models.py:79-94](), [src/free_claude_code/api/admin_static/code_sessions.js:130-207]()

---

# Page: SQLite Persistence & Migrations

# SQLite Persistence & Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smoke/product/test_codex_modes_product_live.py](smoke/product/test_codex_modes_product_live.py)
- [src/free_claude_code/config/paths.py](src/free_claude_code/config/paths.py)
- [src/free_claude_code/runtime/bootstrap.py](src/free_claude_code/runtime/bootstrap.py)
- [src/free_claude_code/runtime/code_sessions_sqlite.py](src/free_claude_code/runtime/code_sessions_sqlite.py)
- [src/free_claude_code/runtime/messaging_import.py](src/free_claude_code/runtime/messaging_import.py)
- [src/free_claude_code/runtime/sqlite_database.py](src/free_claude_code/runtime/sqlite_database.py)
- [src/free_claude_code/runtime/sqlite_migrations/__init__.py](src/free_claude_code/runtime/sqlite_migrations/__init__.py)
- [src/free_claude_code/runtime/sqlite_migrations/v0001_code_schema.py](src/free_claude_code/runtime/sqlite_migrations/v0001_code_schema.py)
- [src/free_claude_code/runtime/sqlite_migrations/v0002_code_permissions.py](src/free_claude_code/runtime/sqlite_migrations/v0002_code_permissions.py)
- [src/free_claude_code/runtime/sqlite_migrations/v0003_code_context_usage.py](src/free_claude_code/runtime/sqlite_migrations/v0003_code_context_usage.py)
- [tests/api/support.py](tests/api/support.py)
- [tests/contracts/test_codex_smoke_storage.py](tests/contracts/test_codex_smoke_storage.py)
- [tests/runtime/test_code_sessions_sqlite.py](tests/runtime/test_code_sessions_sqlite.py)
- [tests/runtime/test_messaging_sqlite.py](tests/runtime/test_messaging_sqlite.py)
- [tests/runtime/test_sqlite_database.py](tests/runtime/test_sqlite_database.py)

</details>



### Purpose and Scope

This page documents the persistence architecture of Free Claude Code (FCC), detailing how local state, coding sessions, chat transcripts, and messaging conversation trees are managed reliably using SQLite. It covers connection lifecycle management and WAL configuration in `runtime/sqlite_database.py` [src/free_claude_code/runtime/sqlite_database.py:1-5], the relational code store in `runtime/code_sessions_sqlite.py` [src/free_claude_code/runtime/code_sessions_sqlite.py:1-1], the messaging store and legacy JSON import pipeline in `runtime/messaging_import.py` [src/free_claude_code/runtime/messaging_import.py:1-10], the versioned migration framework in `runtime/sqlite_migrations/` [src/free_claude_code/runtime/sqlite_migrations/__init__.py:1-6], and the `.fcc` configuration layout defined in `config/paths.py` [src/free_claude_code/config/paths.py:1-2].

Sources: `src/free_claude_code/runtime/sqlite_database.py:1-5`, `src/free_claude_code/runtime/code_sessions_sqlite.py:1-1`, `src/free_claude_code/runtime/messaging_import.py:1-10`, `src/free_claude_code/runtime/sqlite_migrations/__init__.py:1-6`, `src/free_claude_code/config/paths.py:1-2`

---

### File System Layout & The `.fcc` Layout

Free Claude Code centralizes all user configuration, state databases, lock files, logs, and authentication credentials within a single hidden directory in the user's home path, represented by `config_dir_path()` [src/free_claude_code/config/paths.py:28-32].

The standard `.fcc` directory layout comprises:
- `.env`: User-managed environment settings (`managed_env_path()`) [src/free_claude_code/config/paths.py:34-38].
- `fcc.db`: The core shared SQLite database for application and messaging metadata (`fcc_database_path()`) [src/free_claude_code/config/paths.py:64-66].
- `code/code.db`: Relational data store for managed code sessions (`legacy_code_database_path()`) [src/free_claude_code/config/paths.py:69-72].
- `code/code.lock`: Exclusive process lock for code session execution (`code_lock_path()`) [src/free_claude_code/config/paths.py:74-76].
- `auth/`: Directory holding OAuth/credential sidecars like `openai.json` and `github_copilot.json` [src/free_claude_code/config/paths.py:117-132].
- `logs/`: Diagnostic output files including `server.log` [src/free_claude_code/config/paths.py:95-99].

Sources: `src/free_claude_code/config/paths.py:28-132`

---

### Database Foundation & Connection Management (`runtime/sqlite_database.py`)

The foundational database harness is implemented in `src/free_claude_code/runtime/sqlite_database.py` [src/free_claude_code/runtime/sqlite_database.py:1-376]. It manages connection pooling, thread leasing, WAL (Write-Ahead Logging) configuration, and schema validation.

#### Key Classes and Functions
- `SQLiteDatabase`: Manages connection lifecycles, database execution tasks, and cooperative thread access.
- `_connect(path, *, existing, check_same_thread)`: Establishes a raw `sqlite3.Connection` configured with `row_factory = sqlite3.Row`, a 10-second timeout, autocommit enabled, and foreign keys turned on (`PRAGMA foreign_keys = ON`) [src/free_claude_code/runtime/sqlite_database.py:44-60].
- `_schema_version(connection)`: Inspects `PRAGMA user_version` and validates table structures against expected baseline column mappings (`_BASE_COLUMNS` and `_MESSAGING_COLUMNS`) [src/free_claude_code/runtime/sqlite_database.py:63-91].
- `initialize_database(path, legacy_path)`: Applies pending migrations and handles legacy database file relocation atomically [src/free_claude_code/runtime/sqlite_database.py:139-166].

```mermaid
sqliteDiagram
    title "Database Initialization and Schema Validation Flow"
    
    subgraph NaturalLanguageSpace ["Initialization Request"]
        InitReq["initialize_database(path, legacy_path)"]
    end

    subgraph CodeEntitySpace ["Runtime SQLite Module"]
        CheckPath["_check_path(path)"]
        Relocate["_relocate(legacy_path, path)"]
        Connect["_connect(path)"]
        Ver["_schema_version(connection)"]
        Pragma["PRAGMA foreign_keys = ON"]
    end

    InitReq --> CheckPath
    CheckPath --> Relocate
    Relocate --> Connect
    Connect --> Pragma
    Pragma --> Ver
```
Sources: `src/free_claude_code/runtime/sqlite_database.py:1-166`, `tests/runtime/test_sqlite_database.py:23-49`

---

### Code Sessions Relational Store (`runtime/code_sessions_sqlite.py`)

Relational state for coding conversations is maintained through `SQLiteCodeStore` located in `src/free_claude_code/runtime/code_sessions_sqlite.py` [src/free_claude_code/runtime/code_sessions_sqlite.py:1-834]. It implements transaction-owned persistence for sessions, execution runs, code items, and user prompts.

#### Data Model Tables
- `code_sessions`: Tracks metadata such as `id`, `cwd`, `model`, `reasoning_effort`, `harness`, `title`, `revision`, `status`, and `context_used_tokens` [src/free_claude_code/runtime/sqlite_database.py:25-27].
- `code_runs`: Records individual agent execution steps (`session_id`, `id`, `ordinal`, `text`, `status`, `error_details`) [src/free_claude_code/runtime/sqlite_database.py:28-29].
- `code_items`: Stores fine-grained output elements, tool calls, and text hunks tied to runs [src/free_claude_code/runtime/sqlite_database.py:30-30].
- `code_prompts`: Manages interactive input prompts and forms (`session_id`, `id`, `generation`, `form`, `status`) [src/free_claude_code/runtime/sqlite_database.py:31-31].

#### Optimistic Concurrency Control
Updates to sessions enforce strict revision matching via `_update()` [src/free_claude_code/runtime/code_sessions_sqlite.py:81-94]. If an update statement modifies a row count other than `1`, a `CodeConflictError` is raised to prevent concurrent overwrite races:

```python
def _update(
    connection: sqlite3.Connection,
    table: str,
    values: dict[str, object],
    where: str,
    parameters: tuple[object, ...],
) -> None:
    result = connection.execute(
        f"UPDATE {table} SET {','.join(f'{key} = ?' for key in values)} WHERE {where}",
        (*values.values(), *parameters),
    )
    if result.rowcount != 1:
        raise CodeConflictError("This Code session changed. Refresh it and try again.")
```
*(Reference: `src/free_claude_code/runtime/code_sessions_sqlite.py:81-94`)*

```mermaid
sequenceDiagram
    title "Code Session Write and Concurrency Validation Flow"

    participant Client as "SQLiteCodeStore"
    participant DB as "SQLiteDatabase"
    participant Table as "code_sessions Table"

    Client->>DB: database.run(transaction)
    DB->>Table: SELECT * FROM code_sessions WHERE id = ?
    Table-->>DB: Return Session Row (revision = N)
    DB->>Table: UPDATE code_sessions SET revision = N + 1 WHERE id = ? AND revision = N
    alt Rowcount == 1
        Table-->>DB: Success (1 row updated)
        DB-->>Client: Commit Transaction
    else Rowcount != 1
        Table-->>DB: Zero rows updated (Conflict)
        DB-->>Client: Raise CodeConflictError
    end
```
Sources: `src/free_claude_code/runtime/code_sessions_sqlite.py:1-95`, `tests/runtime/test_code_sessions_sqlite.py:26-70`, `src/free_claude_code/runtime/sqlite_database.py:25-33`

---

### Messaging Storage & Legacy Import (`runtime/messaging_sqlite.py` & `messaging_import.py`)

Messaging platform integrations (Discord, Telegram bots driving managed sessions) use `SQLiteMessagingStore` backed by `fcc.db`. 

#### Key Tables
- `messaging_trees`: Associates platform scopes (`platform`, `chat_id`) with root conversation nodes (`root_id`) [src/free_claude_code/runtime/sqlite_database.py:35-36].
- `messaging_nodes`: Represents the tree conversation nodes (`node_id`, `parent_id`, `status_message_id`, `session_id`, `state`) [src/free_claude_code/runtime/sqlite_database.py:37-37].
- `messaging_managed_messages`: Sliding window buffer tracking managed message IDs and directions [src/free_claude_code/runtime/sqlite_database.py:39-39].
- `messaging_legacy_import`: Receipt tracking table ensuring legacy JSON files are imported exactly once [src/free_claude_code/runtime/sqlite_database.py:40-40].

#### Legacy JSON Import Pipeline
The `messaging_import.py` module (`import_legacy`) provides a one-time, best-effort migration of retired messaging JSON files into SQLite tables [src/free_claude_code/runtime/messaging_import.py:1-115]. It parses trees and message logs safely using savepoints (`_try_import`) to ensure partial or corrupted entries are rejected without compromising valid conversational history [src/free_claude_code/runtime/messaging_import.py:117-128].

Sources: `src/free_claude_code/runtime/messaging_import.py:1-115`, `src/free_claude_code/runtime/sqlite_database.py:35-42`, `tests/runtime/test_messaging_sqlite.py:40-64`

---

### Schema Migrations (`runtime/sqlite_migrations/`)

Database schema evolution is managed via an ordered set of migration modules located in `src/free_claude_code/runtime/sqlite_migrations/` [src/free_claude_code/runtime/sqlite_migrations/__init__.py:1-25]. Published migrations are immutable and contiguous.

#### Migration Registry
The `MIGRATIONS` tuple links integer version numbers to upgrade callables:
- `v0001_code_schema.py`: Establishes initial core code session tables.
- `v0002_code_permissions.py`: Adds `mode` and `native_permission_defaults` columns [src/free_claude_code/runtime/sqlite_migrations/v0002_code_permissions.py:1-17].
- `v0003_code_context_usage.py`: Adds `context_used_tokens` tracking to code sessions.
- `v0004_messaging_schema.py`: Introduces messaging trees, nodes, and managed message tables.
- `v0005_active_code_prompts.py`: Refines active prompt state handling.

```python
MIGRATIONS: tuple[tuple[int, Callable[[sqlite3.Connection], None]], ...] = (
    (1, v0001_code_schema.upgrade),
    (2, v0002_code_permissions.upgrade),
    (3, v0003_code_context_usage.upgrade),
    (4, v0004_messaging_schema.upgrade),
    (5, v0005_active_code_prompts.upgrade),
)
```
*(Reference: `src/free_claude_code/runtime/sqlite_migrations/__init__.py:19-25`)*

Sources: `src/free_claude_code/runtime/sqlite_migrations/__init__.py:1-25`, `src/free_claude_code/runtime/sqlite_migrations/v0002_code_permissions.py:1-17`

---

# Page: Messaging Platform Integration

# Messaging Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smoke/lib/e2e.py](smoke/lib/e2e.py)
- [smoke/product/test_messaging_product_live.py](smoke/product/test_messaging_product_live.py)
- [src/free_claude_code/messaging/command_context.py](src/free_claude_code/messaging/command_context.py)
- [src/free_claude_code/messaging/commands.py](src/free_claude_code/messaging/commands.py)
- [src/free_claude_code/messaging/platforms/discord.py](src/free_claude_code/messaging/platforms/discord.py)
- [src/free_claude_code/messaging/platforms/ports.py](src/free_claude_code/messaging/platforms/ports.py)
- [src/free_claude_code/messaging/platforms/telegram.py](src/free_claude_code/messaging/platforms/telegram.py)
- [src/free_claude_code/messaging/platforms/voice_flow.py](src/free_claude_code/messaging/platforms/voice_flow.py)
- [src/free_claude_code/messaging/voice.py](src/free_claude_code/messaging/voice.py)
- [src/free_claude_code/messaging/workflow.py](src/free_claude_code/messaging/workflow.py)
- [tests/messaging/test_handler.py](tests/messaging/test_handler.py)
- [tests/messaging/test_handler_markdown_and_status_edges.py](tests/messaging/test_handler_markdown_and_status_edges.py)
- [tests/messaging/test_messaging.py](tests/messaging/test_messaging.py)
- [tests/messaging/test_platform_voice_flow.py](tests/messaging/test_platform_voice_flow.py)
- [tests/messaging/test_restart_reply_restore.py](tests/messaging/test_restart_reply_restore.py)
- [tests/messaging/test_tree_concurrency.py](tests/messaging/test_tree_concurrency.py)
- [tests/messaging/test_tree_processor.py](tests/messaging/test_tree_processor.py)
- [tests/messaging/test_tree_queue.py](tests/messaging/test_tree_queue.py)
- [tests/messaging/test_tree_repository.py](tests/messaging/test_tree_repository.py)
- [tests/messaging/test_voice_services.py](tests/messaging/test_voice_services.py)

</details>



The Messaging Platform Integration subsystem provides a remote agent interface for Claude Code, allowing users to interact with the CLI via Discord or Telegram bots. It bridges the gap between the asynchronous, event-driven nature of messaging platforms and the stateful, session-based execution of the Claude Code CLI.

The architecture is built around a platform-agnostic core that handles message queuing, conversation state management, and CLI event processing, while delegating platform-specific tasks (like message rendering and API calls) to specialized adapters.

### High-Level Architecture

The integration follows a pipeline where incoming messages are converted into a common format, inserted into a tree-based queue, and then processed by spawning or resuming CLI sessions. The `MessagingWorkflow` orchestrates these transitions [src/free_claude_code/messaging/workflow.py:88-131]().

#### Interaction Flow: Natural Language to CLI Events
The following diagram illustrates how a user message moves from the messaging platform into the `ManagedClaudeSession` and how output is returned.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Message"]
        Platform["MessagingRuntime (Discord/Telegram)"]
    end

    subgraph "Integration Layer"
        IM["IncomingMessage (messaging/models.py)"]
        MW["MessagingWorkflow (messaging/workflow.py)"]
        MT["MessageTree (messaging/trees/runtime.py)"]
        TQM["TreeQueueManager (messaging/trees/manager.py)"]
    end

    subgraph "Code Entity Space (CLI)"
        CSM["ManagedClaudeSessionManager (cli/managed/)"]
        CS["ManagedClaudeSession (cli/managed/)"]
        TB["TranscriptBuffer (messaging/transcript.py)"]
    end

    User --> Platform
    Platform -- "on_message callback" --> MW
    MW -- "wrap" --> IM
    MW -- "admit" --> TQM
    TQM -- "manage" --> MT
    MW -- "get_or_create_session" --> CSM
    CSM -- "spawn/fork" --> CS
    CS -- "yield JSON events" --> MW
    MW -- "accumulate" --> TB
    TB -- "render & rate-limit" --> Platform
```
**Sources:** [src/free_claude_code/messaging/workflow.py:116-143](), [src/free_claude_code/messaging/models.py:9-32](), [src/free_claude_code/messaging/platforms/ports.py:14-30](), [src/free_claude_code/messaging/trees/manager.py:28-50]()

---

## Message Handler & Processing Pipeline

The `MessagingWorkflow` [src/free_claude_code/messaging/workflow.py:88]() serves as the central orchestrator. It uses `MessagingTurnIntake` to handle the entry point of messages [src/free_claude_code/messaging/workflow.py:132-142]().
- **Command Parsing:** The `parse_command_base` utility detects and executes administrative commands like `/clear`, `/stop`, and `/stats` [src/free_claude_code/messaging/command_dispatcher.py:12]().
- **Node Execution:** The `MessagingNodeRunner` [src/free_claude_code/messaging/node_runner.py:32]() handles the lifecycle of a single interaction, including status message updates and error propagation.
- **Event Streaming:** It processes CLI events (e.g., `thinking`, `tool_use`) using `process_parsed_cli_event` to generate user-facing status updates [tests/messaging/test_handler_markdown_and_status_edges.py:8]().

For details, see [Message Handler & Processing Pipeline](#6.1).

**Sources:** [src/free_claude_code/messaging/workflow.py:117-142](), [src/free_claude_code/messaging/command_dispatcher.py:1-12](), [src/free_claude_code/messaging/node_runner.py:32-60]()

---

## Tree-Based Conversation Model

To support complex interactions like branching conversations, the system uses a tree-based model.
- **`MessageTree` & `MessageNode`:** Every interaction is stored as a node. A reply to a previous message forks the conversation from that specific point in the history [src/free_claude_code/messaging/trees/node.py:18-35](), [src/free_claude_code/messaging/trees/runtime.py:11]().
- **`MessageState`:** Nodes transition through `PENDING`, `IN_PROGRESS`, `COMPLETED`, or `ERROR` [src/free_claude_code/messaging/trees/node.py:7-15]().
- **Session Persistence:** The `SessionStore` [src/free_claude_code/messaging/session.py:8]() serializes these trees to `sessions.json`, allowing the bot to resume conversations across restarts [tests/messaging/test_restart_reply_restore.py:8-12]().

For details, see [Tree-Based Conversation Model](#6.2).

**Sources:** [src/free_claude_code/messaging/trees/node.py:7-35](), [src/free_claude_code/messaging/session.py:8-23](), [src/free_claude_code/messaging/trees/manager.py:28-40]()

---

## Discord & Telegram Platform Adapters

The system abstracts platform differences through the `MessagingRuntime` and `OutboundMessenger` protocols [src/free_claude_code/messaging/platforms/ports.py:14-63]().
- **Adapters:** `TelegramRuntime` handles the `python-telegram-bot` SDK lifecycle and inbound event handoff [src/free_claude_code/messaging/platforms/telegram.py:43-85]().
- **Components:** Platforms are bundled into `MessagingPlatformComponents` containing the runtime, outbound messenger, and optional voice cancellation handlers [src/free_claude_code/messaging/platforms/ports.py:92-99]().

For details, see [Discord & Telegram Platform Adapters](#6.3).

**Sources:** [src/free_claude_code/messaging/platforms/ports.py:14-99](), [src/free_claude_code/messaging/platforms/telegram.py:43-85]()

---

## Messaging Rate Limiter & Transcript Rendering

Messaging platforms impose strict rate limits. The integration layer includes a `MessagingRateLimiter` to prevent API exhaustion.
- **Task Compaction:** The `TranscriptBuffer` accumulates small CLI text chunks into larger platform messages.
- **Limiting:** The `MessagingRateLimiter` provides sliding-window protection and fire-and-forget task management [src/free_claude_code/messaging/platforms/telegram.py:74-77]().
- **Formatting:** Platform-specific rendering, such as `render_markdown_to_mdv2` for Telegram, ensures output complies with platform markdown quirks [tests/messaging/test_handler_markdown_and_status_edges.py:9-12]().

For details, see [Rate Limiting, Delivery Failures & Transcript Rendering](#6.4).

**Sources:** [src/free_claude_code/messaging/platforms/telegram.py:74-77](), [tests/messaging/test_handler_markdown_and_status_edges.py:9-12]()

---

## Voice Note Transcription

The integration supports voice-controlled coding by transcribing audio attachments.
- **Pipeline:** When a voice note is received, the `VoiceNoteFlow` [src/free_claude_code/messaging/platforms/telegram.py:78-82]() manages the transcription process.
- **Cancellation:** The `VoiceCancellation` protocol allows the system to stop active transcriptions if a `/stop` command is issued [src/free_claude_code/messaging/platforms/ports.py:73-89]().
- **Transcriber:** Transcription is performed by a `Transcriber` implementation, which may use local Whisper or remote NIM Riva [src/free_claude_code/messaging/platforms/telegram.py:18]().

For details, see [Voice Note Transcription](#6.5).

**Sources:** [src/free_claude_code/messaging/platforms/ports.py:73-89](), [src/free_claude_code/messaging/platforms/telegram.py:78-85](), [src/free_claude_code/messaging/platforms/telegram.py:86-104]()

---

### Integration Entity Map

The following diagram maps the logical messaging components to their concrete implementation classes.

```mermaid
classDiagram
    class MessagingRuntime {
        <<Protocol>>
        +start()
        +quiesce()
        +on_message(handler)
    }
    class MessagingWorkflow {
        -TreeQueueManager _tree_queue
        -SessionStore session_store
        +handle_message(IncomingMessage)
        +restore()
    }
    class TreeQueueManager {
        -dict _trees
        +admit(IncomingMessage)
        +complete_claim(NodeClaim)
        +cancel_node(scope, node_id)
    }
    class SessionStore {
        -str storage_path
        +save_tree_snapshot(TreeSnapshot)
        +load_conversation_snapshot()
    }
    class IncomingMessage {
        +str text
        +str chat_id
        +str platform
        +is_reply()
    }

    MessagingRuntime <|-- TelegramRuntime : [messaging/platforms/telegram.py]
    MessagingWorkflow --> MessagingRuntime : uses
    MessagingWorkflow --> TreeQueueManager : manages [messaging/trees/manager.py]
    MessagingWorkflow --> SessionStore : persists [messaging/session.py]
    TreeQueueManager --> MessageTree : contains [messaging/trees/runtime.py]
    MessagingRuntime ..> IncomingMessage : produces [messaging/models.py]
```
**Sources:** [src/free_claude_code/messaging/platforms/ports.py:14-30](), [src/free_claude_code/messaging/workflow.py:88-143](), [src/free_claude_code/messaging/session.py:8-23](), [src/free_claude_code/messaging/trees/manager.py:28-40](), [src/free_claude_code/messaging/models.py:9-32]()

---

# Page: Message Handler & Processing Pipeline

# Message Handler & Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smoke/lib/e2e.py](smoke/lib/e2e.py)
- [smoke/product/test_messaging_product_live.py](smoke/product/test_messaging_product_live.py)
- [src/free_claude_code/messaging/command_context.py](src/free_claude_code/messaging/command_context.py)
- [src/free_claude_code/messaging/commands.py](src/free_claude_code/messaging/commands.py)
- [src/free_claude_code/messaging/platforms/discord.py](src/free_claude_code/messaging/platforms/discord.py)
- [src/free_claude_code/messaging/platforms/ports.py](src/free_claude_code/messaging/platforms/ports.py)
- [src/free_claude_code/messaging/platforms/telegram.py](src/free_claude_code/messaging/platforms/telegram.py)
- [src/free_claude_code/messaging/platforms/voice_flow.py](src/free_claude_code/messaging/platforms/voice_flow.py)
- [src/free_claude_code/messaging/voice.py](src/free_claude_code/messaging/voice.py)
- [src/free_claude_code/messaging/workflow.py](src/free_claude_code/messaging/workflow.py)
- [tests/messaging/test_handler.py](tests/messaging/test_handler.py)
- [tests/messaging/test_handler_markdown_and_status_edges.py](tests/messaging/test_handler_markdown_and_status_edges.py)
- [tests/messaging/test_messaging.py](tests/messaging/test_messaging.py)
- [tests/messaging/test_platform_voice_flow.py](tests/messaging/test_platform_voice_flow.py)
- [tests/messaging/test_restart_reply_restore.py](tests/messaging/test_restart_reply_restore.py)
- [tests/messaging/test_tree_concurrency.py](tests/messaging/test_tree_concurrency.py)
- [tests/messaging/test_tree_processor.py](tests/messaging/test_tree_processor.py)
- [tests/messaging/test_tree_queue.py](tests/messaging/test_tree_queue.py)
- [tests/messaging/test_tree_repository.py](tests/messaging/test_tree_repository.py)
- [tests/messaging/test_voice_services.py](tests/messaging/test_voice_services.py)

</details>



## Purpose and Scope
This page details the implementation of the messaging handler and processing pipeline within `free-claude-code`. It covers the core coordination logic provided by `MessagingWorkflow`, turn intake, command parsing and the `MessagingCommandContext` protocol, node resolution, the status message lifecycle, CLI event streaming, outbound UI throttling, `MessagingNodeRunner`, and multi-layered error propagation.

---

## Core Architecture & Coordination

The messaging subsystem bridges the Natural Language Space of user interactions (via messaging platform adapters like Discord and Telegram) with the Code Entity Space of the local Claude CLI harness. The central coordinator is `MessagingWorkflow`, which owns state transitions, session tracking, and outbound messaging requests [src/free_claude_code/messaging/workflow.py:88-90]().

### Key Component Architecture

| Component | Responsibility / Code Entity |
| :--- | :--- |
| `MessagingWorkflow` | Central coordinator managing intake, dispatch, and workflow lifecycle [src/free_claude_code/messaging/workflow.py:88]() |
| `MessagingTurnIntake` | Handles incoming message processing, command routing, status generation, and queue admission [src/free_claude_code/messaging/workflow.py:131-140]() |
| `MessagingNodeRunner` | Executes managed CLI sessions and processes parsed event streams into outbound edits [src/free_claude_code/messaging/workflow.py:117-130]() |
| `TreeQueueManager` | Manages `MessageTree` structures, providing FIFO queue concurrency bounds per conversation tree [src/free_claude_code/messaging/workflow.py:145-163]() |
| `MessagingCommandContext` | Protocol defining operations required by slash commands against the workflow [src/free_claude_code/messaging/command_context.py:37-97]() |

### Pipeline Data Flow Diagram

This diagram bridges the Natural Language Space to Code Entity Space by mapping platform events to internal Python classes and methods.

```mermaid
graph TD
    User["UserMessage"] --> Platform["MessagingPlatformAdapter"]
    Platform -- "IncomingMessage" --> Workflow["MessagingWorkflow.handle_message()"]
    
    subgraph "Intake & Command Dispatch [src/free_claude_code/messaging/]"
        Workflow --> Intake["MessagingTurnIntake.handle_message()"]
        Intake --> CmdCheck{"parse_command_base()"}
        CmdCheck -- "/stop" --> StopCmd["MessagingWorkflow.stop_all_tasks()"]
        CmdCheck -- "/clear" --> ClearCmd["MessagingWorkflow.clear_chat()"]
    end

    subgraph "Execution Pipeline [src/free_claude_code/messaging/]"
        CmdCheck -- "No" --> Resolve["MessagingWorkflow.resolve_reply()"]
        Resolve --> Admit["TreeQueueManager.admit()"]
        Admit -- "NodeClaim" --> Runner["MessagingNodeRunner.process_node()"]
        Runner --> CLI["ManagedClaudeSession.start_task()"]
    end

    CLI -- "JSON Events" --> EventPipe["process_parsed_cli_event()"]
    EventPipe --> UI["TranscriptBuffer & OutboundMessenger"]
```
Sources: [src/free_claude_code/messaging/workflow.py:88-140](), [src/free_claude_code/messaging/command_dispatcher.py:12](), [src/free_claude_code/messaging/trees/manager.py:201-220]()

---

## Command Parsing & `MessagingCommandContext`

Slash commands (`/stop`, `/clear`, `/stats`, etc.) are parsed via `parse_command_base` [src/free_claude_code/messaging/workflow.py:12]() and evaluated against the `MessagingCommandContext` protocol [src/free_claude_code/messaging/command_context.py:37-97]().

*   **`/stop`**: Handled globally via `stop_all_tasks`, which cancels all active nodes and pending voice transcriptions, returning a `StopOutcome` summary [src/free_claude_code/messaging/command_context.py:21-35](). Targeted stops resolve the reply context to terminate specific subtrees.
*   **`/clear`**: Standalone `/clear` invokes `clear_chat`, wiping tracked message IDs for the chat and resetting the session store [src/free_claude_code/messaging/command_context.py:75-77](). Reply-scoped `/clear` invokes `clear_reply` to prune literal subtrees [src/free_claude_code/messaging/command_context.py:67-73]().
*   **`/stats`**: Queries active conversation trees and execution metrics [src/free_claude_code/messaging/command_context.py:63-65]().

Sources: [src/free_claude_code/messaging/command_context.py:37-97](), [src/free_claude_code/messaging/workflow.py:12]()

---

## Node Resolution & Status Message Lifecycle

Every prompt admission creates or associates a status message providing real-time feedback to the user.

### Status States
*   **Launching**: Default initial state for a new conversation root [tests/messaging/test_handler.py:166]().
*   **Queued**: Assigned when a tree is actively processing another node. Includes queue position indicators (e.g., `"position 3"`) [tests/messaging/test_handler.py:180-184]().
*   **Continuing**: Used when a user replies to an existing completed node or status message [tests/messaging/test_handler.py:174-175]().

When a user replies to a bot status message, `resolve_reply` resolves the platform `reply_to_message_id` back to its target `MessageNode` using `TreeQueueManager.resolve_node_id` [tests/messaging/test_restart_reply_restore.py:190]().

Sources: [src/free_claude_code/messaging/workflow.py:131-140](), [tests/messaging/test_handler.py:163-189](), [tests/messaging/test_restart_reply_restore.py:66-100]()

---

## CLI Event Streaming & UI Throttling

`MessagingNodeRunner.process_node` executes the managed CLI session and consumes its asynchronous JSON event stream.

### Event Processing & Throttling Diagram

This diagram maps streaming events from the CLI runtime to outbound platform updates.

```mermaid
sequenceDiagram
    participant R as MessagingNodeRunner
    participant P as NodeEventPipeline
    participant T as TranscriptBuffer
    participant O as OutboundMessenger

    R->>R: get_or_create_session()
    R->>R: session.start_task(prompt)
    loop CLI Events
        R->>P: process_parsed_cli_event(event)
        P->>T: update buffer (text/tool/thinking)
        T->>O: queue_edit_message(formatted_md)
        Note over O: Throttled by MessagingRateLimiter
    end
    R->>R: complete_claim()
```
Sources: [src/free_claude_code/messaging/workflow.py:117-130](), [src/free_claude_code/messaging/node_event_pipeline.py:8]()

### Implementation Details
*   **Event Processing**: `process_parsed_cli_event` routes incoming event types (`text`, `thinking`, `tool_use`, `session_info`) into the `TranscriptBuffer` [src/free_claude_code/messaging/node_event_pipeline.py:8]().
*   **Throttling**: `OutboundMessenger` implementations use `MessagingRateLimiter` to collapse rapid edits into batched platform updates, preventing rate limits (`429 Too Many Requests`) [src/free_claude_code/messaging/platforms/telegram.py:73-77]().
*   **Markdown Rendering**: Platform profiles (such as Telegram MarkdownV2) handle syntax normalization and escape sequences via `render_markdown_to_mdv2` [tests/messaging/test_handler_markdown_and_status_edges.py:67-143]().

Sources: [src/free_claude_code/messaging/workflow.py:117-130](), [src/free_claude_code/messaging/platforms/telegram.py:73-82](), [tests/messaging/test_handler_markdown_and_status_edges.py:67-91]()

---

## Error Propagation & Resilience

Errors are handled across three distinct architectural tiers:

1.  **Node Level**: If `process_node` catches an exception during execution, it marks the node as `MessageState.ERROR` and updates the status message with failure diagnostics [tests/messaging/test_handler_markdown_and_status_edges.py:216-225]().
2.  **Tree Level**: `TreeQueueManager` isolates processor boundary failures via `unexpected_failure_callback`, marking all affected nodes in the tree as failed [tests/messaging/test_tree_processor.py:168-208]().
3.  **Cancellation Ownership**: `cancel_node` returns `CancellationResult` structures designating whether UI ownership belongs to the active `Runner` or the queued `Workflow` [tests/messaging/test_tree_processor.py:51-78]().

Sources: [src/free_claude_code/messaging/workflow.py:145-163](), [tests/messaging/test_tree_processor.py:51-208](), [tests/messaging/test_handler_markdown_and_status_edges.py:216-225]()

---

# Page: Tree-Based Conversation Model

# Tree-Based Conversation Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/free_claude_code/runtime/code_sessions_sqlite.py](src/free_claude_code/runtime/code_sessions_sqlite.py)
- [src/free_claude_code/runtime/messaging_import.py](src/free_claude_code/runtime/messaging_import.py)
- [src/free_claude_code/runtime/sqlite_database.py](src/free_claude_code/runtime/sqlite_database.py)
- [src/free_claude_code/runtime/sqlite_migrations/__init__.py](src/free_claude_code/runtime/sqlite_migrations/__init__.py)
- [tests/messaging/test_handler.py](tests/messaging/test_handler.py)
- [tests/messaging/test_handler_markdown_and_status_edges.py](tests/messaging/test_handler_markdown_and_status_edges.py)
- [tests/messaging/test_messaging.py](tests/messaging/test_messaging.py)
- [tests/messaging/test_restart_reply_restore.py](tests/messaging/test_restart_reply_restore.py)
- [tests/messaging/test_tree_concurrency.py](tests/messaging/test_tree_concurrency.py)
- [tests/messaging/test_tree_processor.py](tests/messaging/test_tree_processor.py)
- [tests/messaging/test_tree_queue.py](tests/messaging/test_tree_queue.py)
- [tests/messaging/test_tree_repository.py](tests/messaging/test_tree_repository.py)
- [tests/runtime/test_code_sessions_sqlite.py](tests/runtime/test_code_sessions_sqlite.py)
- [tests/runtime/test_messaging_sqlite.py](tests/runtime/test_messaging_sqlite.py)
- [tests/runtime/test_sqlite_database.py](tests/runtime/test_sqlite_database.py)

</details>



This page details the tree-based conversation architecture used by Free Claude Code’s messaging subsystem to manage asynchronous multi-turn interactions across platforms like Telegram and Discord. It covers state definitions (`MessageNode`, `MessageTree`, `MessageState`), queue management (`TreeQueueManager`), execution (`TreeQueueProcessor`), durable persistence (`SQLiteMessagingStore`), and restart reconciliation rules.

---

## 1. Core Data Structures (`MessageNode`, `MessageTree`, `MessageState`)

Conversations are modeled as rooted directed trees where each node corresponds to a user prompt and its associated status lifecycle.

### `MessageState` & `MessageNode`
A `MessageNode` encapsulates a single user prompt, its execution state, and its binding to a Claude CLI session [src/free_claude_code/messaging/trees/node.py:7-35]().
* **States (`MessageState`)**: Nodes transition through `PENDING`, `IN_PROGRESS`, `COMPLETED`, and `ERROR` [src/free_claude_code/messaging/trees/node.py:7-10]().
* **Graph Topology**: Each node maintains a `parent_id`, `parent_reference_id`, and `children_ids` to track forks and replies [src/free_claude_code/messaging/trees/node.py:10-24]().
* **Session Binding**: Holds the `session_id` returned by the CLI manager when a subprocess executes the prompt [src/free_claude_code/messaging/trees/node.py:33-33]().

### `MessageTree` & `MessageTreeGraph`
A `MessageTree` manages the root node for a chat scope (`MessageScope`) and coordinates graph-level updates [src/free_claude_code/messaging/trees/runtime.py:11-26]().
* **Queueing**: Each tree instantiates a local `MessageNodeQueue` ensuring single-thread FIFO execution per chat channel [src/free_claude_code/messaging/trees/runtime.py:11-26]().
* **Graph Integrity**: `MessageTreeGraph` validates node additions, duplicate check prohibitions, and reference resolution [src/free_claude_code/messaging/trees/graph.py:6-8]().

**Diagram: Conversation Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserMsg["IncomingMessage"]
        BotReply["StatusMessage"]
    end

    subgraph "CodeEntitySpace"
        MN["MessageNode"]
        MT["MessageTree"]
        CS["ManagedClaudeSession"]
    end

    UserMsg -->|represented_by| MN
    MN -->|member_of| MT
    MN -->|executes_via| CS
    MN -->|State_PENDING| Q["MessageNodeQueue"]
    Q -->|State_IN_PROGRESS| CS
    CS -->|Success| SC["State_COMPLETED"]
    CS -->|Failure| SE["State_ERROR"]
```
Sources: [src/free_claude_code/messaging/trees/node.py:7-35](), [src/free_claude_code/messaging/trees/runtime.py:11-26](), [src/free_claude_code/messaging/trees/graph.py:6-8]()

---

## 2. TreeQueueManager

The `TreeQueueManager` coordinates admissions, claims, concurrency boundaries, and sub-tree pruning across chat scopes [src/free_claude_code/messaging/trees/manager.py:9-17]().

### Request Lifecycle
1. **Admission**: `TreeQueueManager.admit` receives an `IncomingMessage`, resolving its parent through `reply_to_message_id`, and adds a new `MessageNode` to the appropriate `MessageTree` [src/free_claude_code/messaging/trees/manager.py:71-83]().
2. **Claiming**: If the tree has no active task, it yields a `NodeClaim`. Otherwise, it returns a `QueueDecision` indicating its position in the `MessageNodeQueue` [src/free_claude_code/messaging/trees/transitions.py:14-19]().
3. **Completion**: When a task concludes, `complete_claim` marks the node as `COMPLETED` and automatically dispatches the next queued node [src/free_claude_code/messaging/trees/manager.py:55-56]().

### Concurrency & Cleanup
* **Isolation**: Different chat scopes execute in parallel, while nodes within the same chat scope queue strictly FIFO [tests/messaging/test_tree_concurrency.py:112-150]().
* **Global Stop**: `cancel_all` terminates active execution and queued items across all trees [src/free_claude_code/messaging/trees/manager.py:178-186]().
* **Subtree Removal**: `remove_message_subtree` prunes forked branches and cancels active tasks bound to them [src/free_claude_code/messaging/trees/manager.py:205-210]().

**Diagram: Tree Execution Flow**
```mermaid
sequenceDiagram
    participant P as "MessagingPlatform"
    participant W as "MessagingWorkflow"
    participant QM as "TreeQueueManager"
    participant PROC as "TreeQueueProcessor"
    participant T as "MessageTree"

    P->>W: "handle_message(IncomingMessage)"
    W->>QM: "admit(IncomingMessage)"
    QM->>T: "add_node(...)"
    alt NodeCanStart
        QM-->>W: "NodeClaim"
        W->>PROC: "launch(NodeClaim)"
        PROC->>W: "_process_node(NodeClaim)"
    else TreeBusy
        QM-->>W: "QueueDecision(position=N)"
        T->>T: "MessageNodeQueue.put(node_id)"
    end
```
Sources: [src/free_claude_code/messaging/workflow.py:108-130](), [src/free_claude_code/messaging/trees/manager.py:66-105]()

---

## 3. TreeQueueProcessor

The `TreeQueueProcessor` (or `TreeQueueProcessor` class in `processor.py`) bridges the queue manager and the workflow execution handler [src/free_claude_code/messaging/trees/processor.py:22-45]().
* **Task Ownership**: Manages running asyncio tasks associated with each active `NodeClaim`, ensuring proper cancellation propagation and cleanup [src/free_claude_code/messaging/trees/processor.py:69-105]().
* **Error Propagation**: Catches unhandled processor exceptions, translates them into `FailureResult` structures, and updates the node state to `ERROR` without crashing the manager loop [tests/messaging/test_tree_processor.py:171-209]().

Sources: [src/free_claude_code/messaging/trees/processor.py:22-105](), [tests/messaging/test_tree_processor.py:171-209]()

---

## 4. Tree Repository & SQLite Persistence

Conversation state and message mappings are persisted transactionally using `SQLiteMessagingStore` backed by `SQLiteDatabase` [src/free_claude_code/runtime/messaging_sqlite.py:17-45]().

### Persistence Schema & Operations
* **Tables**: State is stored across `messaging_trees`, `messaging_nodes`, `messaging_references`, and `messaging_managed_messages` [src/free_claude_code/runtime/sqlite_database.py:35-41]().
* **Snapshots**: `commit_trees` serializes conversation trees into relational rows atomically within a database transaction [src/free_claude_code/runtime/messaging_sqlite.py:50-65]().
* **Legacy Migration**: `import_legacy` automatically converts legacy JSON storage payloads into SQLite rows during bootstrap [src/free_claude_code/runtime/messaging_import.py:1-50]().

Sources: [src/free_claude_code/runtime/messaging_sqlite.py:17-65](), [src/free_claude_code/runtime/sqlite_database.py:35-41]()

---

## 5. Restart Reconciliation & Ownership Rules

When the application restarts, conversation trees are restored from SQLite, and active tasks undergo reconciliation [tests/messaging/test_restart_reply_restore.py:59-96]().

### Reconciliation Steps
1. **Stale Node Detection**: Nodes persisted in `IN_PROGRESS` or `PENDING` are identified as interrupted because their underlying subprocesses no longer exist [src/free_claude_code/messaging/trees/manager.py:98-102]().
2. **Error State Transition**: Stale nodes are transitioned to `ERROR` state during initialization [src/free_claude_code/messaging/trees/manager.py:112-114]().
3. **Reply Routing Integrity**: Status message ID mappings are rebuilt, allowing users to reply to historical status messages across restarts [tests/messaging/test_restart_reply_restore.py:59-96]().

Sources: [tests/messaging/test_restart_reply_restore.py:59-96](), [src/free_claude_code/messaging/trees/manager.py:98-114]()

---

# Page: Discord & Telegram Platform Adapters

# Discord & Telegram Platform Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smoke/lib/e2e.py](smoke/lib/e2e.py)
- [smoke/product/test_messaging_product_live.py](smoke/product/test_messaging_product_live.py)
- [src/free_claude_code/messaging/command_context.py](src/free_claude_code/messaging/command_context.py)
- [src/free_claude_code/messaging/commands.py](src/free_claude_code/messaging/commands.py)
- [src/free_claude_code/messaging/delivery_failures/__init__.py](src/free_claude_code/messaging/delivery_failures/__init__.py)
- [src/free_claude_code/messaging/delivery_failures/decision.py](src/free_claude_code/messaging/delivery_failures/decision.py)
- [src/free_claude_code/messaging/delivery_failures/queue.py](src/free_claude_code/messaging/delivery_failures/queue.py)
- [src/free_claude_code/messaging/limiter.py](src/free_claude_code/messaging/limiter.py)
- [src/free_claude_code/messaging/platforms/discord.py](src/free_claude_code/messaging/platforms/discord.py)
- [src/free_claude_code/messaging/platforms/ports.py](src/free_claude_code/messaging/platforms/ports.py)
- [src/free_claude_code/messaging/platforms/telegram.py](src/free_claude_code/messaging/platforms/telegram.py)
- [src/free_claude_code/messaging/platforms/telegram_io.py](src/free_claude_code/messaging/platforms/telegram_io.py)
- [src/free_claude_code/messaging/platforms/voice_flow.py](src/free_claude_code/messaging/platforms/voice_flow.py)
- [src/free_claude_code/messaging/voice.py](src/free_claude_code/messaging/voice.py)
- [src/free_claude_code/messaging/workflow.py](src/free_claude_code/messaging/workflow.py)
- [tests/messaging/test_delivery_failure_behavior.py](tests/messaging/test_delivery_failure_behavior.py)
- [tests/messaging/test_delivery_failures.py](tests/messaging/test_delivery_failures.py)
- [tests/messaging/test_limiter.py](tests/messaging/test_limiter.py)
- [tests/messaging/test_platform_voice_flow.py](tests/messaging/test_platform_voice_flow.py)
- [tests/messaging/test_voice_services.py](tests/messaging/test_voice_services.py)
- [tests/test_thread_diagnostics.py](tests/test_thread_diagnostics.py)

</details>



The purpose and scope of this page cover the `MessagingPlatform` abstract base class and its concrete Discord and Telegram implementations (`DiscordPlatform` and `TelegramPlatform`) [messaging/platforms/ports.py:52-75](). These adapters manage platform connections, message sending, editing, deletion (`send`/`edit`/`delete`), platform-specific `io` modules, user/channel access controls (`allowed_channels`/`allowed_users`), markdown rendering, media attachments, and the platform factory.

---

## Architecture Overview & Platform Factory

The platform adapters wrap third-party libraries (`discord.py` and `python-telegram-bot`) to expose a unified interface to the `MessagingWorkflow` engine. The factory pattern creates instances based on runtime configuration.

### Code Entity Relationship Diagram

This diagram maps natural language concepts to concrete code entities in the platform subsystem.

Title: Messaging Platform Data Flow
```mermaid
graph TD
    subgraph "External_Networks"
        D_API["DiscordGateway"]
        T_API["TelegramBotAPI"]
    end

    subgraph "Platform_Adapters"
        DP["DiscordPlatform"]
        TP["TelegramPlatform"]
        D_Client["_DiscordClient"]
    end

    subgraph "Processing_Layer"
        ML["MessagingRateLimiter"]
        MH["MessagingWorkflow"]
        VT["VoiceNoteFlow"]
    end

    D_API -->|on_message| D_Client
    D_Client -->|_handle_client_message| DP
    T_API -->|poll/webhook| TP
    
    DP -->|handle| VT
    TP -->|handle| VT
    
    DP -->|IncomingMessage| MH
    TP -->|IncomingMessage| MH
    
    MH -->|queue_send_message| ML
    ML -->|execute_callback| DP
    ML -->|execute_callback| TP
    
    DP -.->|API_Request| D_API
    TP -.->|API_Request| T_API
```
Sources: [messaging/platforms/discord.py:72-74](), [messaging/platforms/telegram.py:141-152](), [messaging/platforms/voice_flow.py:80-121](), [messaging/workflow.py:99-105]()

---

## Discord Implementation (`DiscordPlatform`)

The `DiscordPlatform` class utilizes `discord.py` to handle Discord gateway events and channel interactions [messaging/platforms/discord.py:56-74]().

### Key Features & Implementation Details
*   **Allowed Channels**: Restricts processing to a configured whitelist of channel IDs via `allowed_channel_ids` [messaging/platforms/discord.py:110]().
*   **Message Truncation**: Automatically slices messages exceeding Discord's character limits [messaging/platforms/discord.py:326-331]().
*   **Status Formatting**: Uses `format_status_discord` for CLI progress updates [messaging/rendering/discord_markdown.py:39-44]().
*   **Internal Client**: Encapsulates event loops inside `_DiscordClient` [messaging/platforms/discord.py:56-74]().

Sources: [messaging/platforms/discord.py:56-142](), [messaging/platforms/discord.py:326-331](), [messaging/rendering/discord_markdown.py:39-44]()

---

## Telegram Implementation (`TelegramPlatform`)

The `TelegramPlatform` targets the Telegram Bot API using `python-telegram-bot`.

### Key Features & Implementation Details
*   **User Filtering**: Enforces access permissions via `allowed_user_id` [messaging/platforms/telegram.py:82]().
*   **Retry & Error Handling**: Implements `_with_retry` to manage `NetworkError`, `RetryAfter` (FloodWait), and Markdown parse errors [messaging/platforms/telegram.py:203-258]().
*   **Markdown Fallback**: Retries unparseable `MarkdownV2` payloads as plain text by stripping `parse_mode` [messaging/platforms/telegram.py:246-253]().
*   **Telegram IO Module**: Manages polling and webhook dispatching via `telegram_io` helpers [messaging/platforms/telegram_io.py:1-50]().

Sources: [messaging/platforms/telegram.py:51-107](), [messaging/platforms/telegram.py:203-258](), [messaging/platforms/telegram_io.py:1-50]()

---

## Audio Attachment & Voice Note Handling

Both platforms delegate voice notes and binary attachments to the `VoiceNoteFlow` processing pipeline [messaging/platforms/voice_flow.py:80-121]().

### Workflow Steps
1.  **Metadata Inspection**: Validates audio attachments using `is_audio_metadata` and `audio_suffix_from_metadata` [messaging/platforms/voice_flow.py:8-15]().
2.  **Status Feedback**: Dispatches a transcribing indicator via `queue_send_message` [messaging/platforms/voice_flow.py:99-107]().
3.  **Transcription**: Invokes local or API-backed `Transcriber` instances [messaging/messaging/voice.py:133-159]().
4.  **Forwarding**: Transforms the result into an `IncomingMessage` for `MessagingWorkflow` [messaging/platforms/voice_flow.py:110-116]().

Sources: [messaging/platforms/voice_flow.py:8-121](), [messaging/voice.py:133-159]()

---

## Markdown Rendering & Normalization

Adapters convert standard Markdown into platform-specific syntax using isolated profiles.

| Feature | Discord (`discord_markdown.py`) | Telegram (`telegram_markdown.py`) |
| :--- | :--- | :--- |
| **Bold** | `**text**` [messaging/rendering/discord_markdown.py:29-31]() | `*text*` (escaped) [messaging/rendering/telegram_markdown.py:34-36]() |
| **Code** | `` `code` `` [messaging/rendering/discord_markdown.py:34-36]() | `` `code` `` (escaped) [messaging/rendering/telegram_markdown.py:39-41]() |
| **Tables** | GFM Tables via `normalize_gfm_tables` [messaging/rendering/markdown_tables.py:21-49]() | Converted to code blocks [messaging/rendering/telegram_markdown.py:117-126]() |
| **Escaping** | `\*_`~\|>` [messaging/rendering/discord_markdown.py:12]() | `\_*[]()~`>#+-=|{}.!` [messaging/rendering/telegram_markdown.py:11]() |

### Code Entity Space Bridge

Title: Platform Rendering Logic Association
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        R1["Discord Bold"]
        R2["Telegram Code"]
        R3["Table Fixup"]
    end

    subgraph "Code_Entity_Space"
        F1["discord_bold"]
        F2["mdv2_code_inline"]
        F3["normalize_gfm_tables"]
        P1["render_markdown_to_mdv2"]
    end

    R1 --- F1
    R2 --- F2
    R3 --- F3
    F2 --> P1
    F3 --> P1
```
Sources: [messaging/rendering/markdown_tables.py:21-49](), [messaging/rendering/discord_markdown.py:29-31](), [messaging/rendering/telegram_markdown.py:34-41](), [messaging/rendering/telegram_markdown.py:52-142]()

---

# Page: Rate Limiting, Delivery Failures & Transcript Rendering

# Rate Limiting, Delivery Failures & Transcript Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smoke/lib/e2e.py](smoke/lib/e2e.py)
- [smoke/product/test_messaging_product_live.py](smoke/product/test_messaging_product_live.py)
- [src/free_claude_code/messaging/command_context.py](src/free_claude_code/messaging/command_context.py)
- [src/free_claude_code/messaging/commands.py](src/free_claude_code/messaging/commands.py)
- [src/free_claude_code/messaging/delivery_failures/__init__.py](src/free_claude_code/messaging/delivery_failures/__init__.py)
- [src/free_claude_code/messaging/delivery_failures/decision.py](src/free_claude_code/messaging/delivery_failures/decision.py)
- [src/free_claude_code/messaging/delivery_failures/queue.py](src/free_claude_code/messaging/delivery_failures/queue.py)
- [src/free_claude_code/messaging/limiter.py](src/free_claude_code/messaging/limiter.py)
- [src/free_claude_code/messaging/platforms/discord.py](src/free_claude_code/messaging/platforms/discord.py)
- [src/free_claude_code/messaging/platforms/ports.py](src/free_claude_code/messaging/platforms/ports.py)
- [src/free_claude_code/messaging/platforms/telegram.py](src/free_claude_code/messaging/platforms/telegram.py)
- [src/free_claude_code/messaging/platforms/telegram_io.py](src/free_claude_code/messaging/platforms/telegram_io.py)
- [src/free_claude_code/messaging/platforms/voice_flow.py](src/free_claude_code/messaging/platforms/voice_flow.py)
- [src/free_claude_code/messaging/voice.py](src/free_claude_code/messaging/voice.py)
- [src/free_claude_code/messaging/workflow.py](src/free_claude_code/messaging/workflow.py)
- [tests/messaging/test_delivery_failure_behavior.py](tests/messaging/test_delivery_failure_behavior.py)
- [tests/messaging/test_delivery_failures.py](tests/messaging/test_delivery_failures.py)
- [tests/messaging/test_limiter.py](tests/messaging/test_limiter.py)
- [tests/messaging/test_platform_voice_flow.py](tests/messaging/test_platform_voice_flow.py)
- [tests/messaging/test_voice_services.py](tests/messaging/test_voice_services.py)
- [tests/test_thread_diagnostics.py](tests/test_thread_diagnostics.py)

</details>



## Purpose and Scope

This page covers the core subsystems responsible for robust platform integration in Free Claude Code's messaging bridge:
1. **MessagingRateLimiter**: Thread-safe outgoing request throttling via sliding windows and task compaction (deduplication) [src/free_claude_code/messaging/limiter.py:18-50]().
2. **Delivery Failures Decision Engine & Queue**: Pure rule evaluation for platform delivery errors (`delivery_failures`), retry/resend policies, attempt budgeting, and queue pausing (`PlatformRateLimited`) [src/free_claude_code/messaging/delivery_failures/__init__.py:1-8](), [src/free_claude_code/messaging/delivery_failures/decision.py:1-92]().
3. **Transcript Rendering & CLI Event Parsing**: Transforming raw Claude Code CLI event streams into structured segment buffers (`TranscriptBuffer`) and rendering them into platform-specific markup (e.g., Telegram `MarkdownV2`) [src/free_claude_code/messaging/transcript.py:28-211]().

---

## Messaging Rate Limiter & Task Compaction

The `MessagingRateLimiter` centralizes all outgoing platform requests for a single messaging runtime. It prevents rate limit violations and platform error cascades using proactive sliding-window limiting, reactive backoff for rate limits, and task compaction.

### Key Components & Implementation

* **SlidingWindowLimiter**: Implements a strict window where at most `rate_limit` acquisitions occur within any `rate_window` interval, gating the background worker [src/free_claude_code/messaging/limiter.py:33](), [src/free_claude_code/messaging/limiter.py:89]().
* **Task Compaction (Deduplication)**: Messaging platforms enforce strict limits on frequent message edits. The limiter uses a `dedup_key` (such as a message ID). When multiple updates arrive for the same `dedup_key` before execution, the old function callback is replaced with the latest content, and all associated `asyncio.Future` objects are linked to resolve to the final execution result [src/free_claude_code/messaging/limiter.py:36-39](), [src/free_claude_code/messaging/limiter.py:75-76](), [tests/messaging/test_limiter.py:76-94]().
* **FloodWait & Pause Handling**: When a platform call raises a rate limit error, `queue_pause` calculates the required cooldown. The background worker updates `self._paused_until` and suspends task execution without dropping pending futures [src/free_claude_code/messaging/limiter.py:114-120](), [src/free_claude_code/messaging/delivery_failures/queue.py:1]().

### Limiter Request Pipeline

Title: Limiter Request Pipeline

```mermaid
graph TD
    A["Caller"] -- "enqueue(dedup_key, func)" --> B["MessagingRateLimiter"]
    subgraph "Queue Logic (enqueue)"
        B -- "Check _queue_map" --> C{"Key Exists?"}
        C -- "Yes" --> D["Replace func, append Future"]
        C -- "No" --> E["Add to _queue_list & _queue_map"]
    end
    E --> F["Notify _condition"]
    D --> F
    F --> G["_worker Task"]
    subgraph "Worker Loop (_worker)"
        G -- "Wait for _condition" --> H["Pop dedup_key"]
        H -- "async with self.limiter" --> I["SlidingWindowLimiter"]
        I -- "Success" --> J["Execute func()"]
        J -- "Result/Exception" --> K["Set all Futures for key"]
    end
```

Sources: [src/free_claude_code/messaging/limiter.py:62-131](), [tests/messaging/test_limiter.py:76-126]()

---

## Delivery Failures: Decision Engine & Queue Pausing

When outbound messaging calls fail (due to network drops, markdown parsing errors, missing messages, or rate limits), adapters translate exceptions into a `DeliveryFailure` object. The pure decision engine in `delivery_failures.decision` determines the recovery action [src/free_claude_code/messaging/delivery_failures/__init__.py:1-8](), [src/free_claude_code/messaging/delivery_failures/decision.py:28-32]().

### Decision Matrix & Attempt Budgeting

The budget allows a maximum of `MAX_ATTEMPTS = 3` across network errors and rate limits combined [src/free_claude_code/messaging/delivery_failures/decision.py:6]().

| Failure Kind | Condition / State | Decision Result | Behavior |
| :--- | :--- | :--- | :--- |
| `UNMODIFIED` / `GONE` | `suppress_known=True` | `Ignore()` | Treat call as successfully delivered [src/free_claude_code/messaging/delivery_failures/decision.py:79-80]() |
| `UNMODIFIED` / `GONE` | `suppress_known=False` | `Raise()` | Raise the underlying error [src/free_claude_code/messaging/delivery_failures/decision.py:80]() |
| `UNPARSEABLE` | `formatted=True` | `RetryPlain()` | Strip formatting markup and resend without spending budget [src/free_claude_code/messaging/delivery_failures/decision.py:81-82]() |
| `RATE_LIMITED` | `attempts < MAX_ATTEMPTS` | `Retry(retry_after)` | Wait `retry_after` seconds and retry [src/free_claude_code/messaging/delivery_failures/decision.py:83-85]() |
| `RATE_LIMITED` | `attempts >= MAX_ATTEMPTS` | `RateLimited(retry_after)` | Out of attempts; pause queue worker [src/free_claude_code/messaging/delivery_failures/decision.py:86]() |
| `NETWORK` | `attempts < MAX_ATTEMPTS` | `Retry(2 ** (attempts - 1))` | Exponential backoff retry [src/free_claude_code/messaging/delivery_failures/decision.py:87-89]() |
| `REJECTED` | Any | `Raise()` | Fail immediately [src/free_claude_code/messaging/delivery_failures/decision.py:91-92]() |

### Delivery Failure Decision Mapping

Title: Delivery Failure Decision Mapping

```mermaid
graph TD
    A["DeliveryFailure (kind, retry_after)"] --> B["decide(failure, state)"]
    subgraph "Decision Code Entities"
    B --> C["Ignore()"]
    B --> D["RetryPlain()"]
    B --> E["Retry(delay)"]
    B --> F["RateLimited(retry_after)"]
    B --> G["Raise()"]
    end
    C --> H["Treat as Delivered"]
    D --> I["Resend without Markdown"]
    E --> J["Backoff & Retry Attempt"]
    F --> K["Pause Limiter Worker"]
    G --> L["Propagate Exception"]
```

Sources: [src/free_claude_code/messaging/delivery_failures/decision.py:76-92](), [src/free_claude_code/messaging/delivery_failures/queue.py:1]()

---

## Transcript Rendering & CLI Event Parsing

The transcript subsystem parses streaming JSON event outputs from managed Claude Code CLI subprocesses and aggregates them into an ordered list of `Segment` objects [src/free_claude_code/messaging/transcript.py:28-211]().

### Event Parsing & Segment Types

Incoming CLI events (`text_delta`, `thinking_delta`, `tool_use_start`, `tool_result`) are processed into typed segments inside `TranscriptBuffer`:
* **ThinkingSegment**: Captures reasoning blocks, supporting truncation via `thinking_tail_max` [src/free_claude_code/messaging/transcript.py:37-56]()
* **TextSegment**: Standard assistant text rendering [src/free_claude_code/messaging/transcript.py:59-77]()
* **ToolCallSegment**: Displays invoked tool names while hiding verbose arguments [src/free_claude_code/messaging/transcript.py:80-97]()
* **SubagentSegment**: Composite segment tracking subtasks, active tools, and nested execution depths using `_subagent_stack` [src/free_claude_code/messaging/transcript.py:134-181](), [src/free_claude_code/messaging/transcript.py:328-385]()

### Natural Language Space to Code Entity Space: Transcript Mapping

Title: Transcript Mapping from CLI Events to Buffer Segments

```mermaid
graph LR
    subgraph "Natural Language & CLI Event Space"
        E1["Assistant Text Delta"]
        E2["Reasoning / Thinking Delta"]
        E3["Subagent Task Start"]
        E4["Tool Invocation"]
    end

    subgraph "Code Entity Space (TranscriptBuffer)"
        S1["TextSegment"]
        S2["ThinkingSegment"]
        S3["SubagentSegment"]
        S4["ToolCallSegment"]
    end

    E1 -- "apply()" --> S1
    E2 -- "apply()" --> S2
    E3 -- "push(_subagent_stack)" --> S3
    E4 -- "set_current_tool_call()" --> S4
```

Sources: [src/free_claude_code/messaging/transcript.py:28-195](), [src/free_claude_code/messaging/transcript.py:246-320]()

### Telegram Markdown & Escaping Pipeline

Platform-agnostic render contexts (`RenderCtx`) feed into target renderers. For Telegram, `render_markdown_to_mdv2` normalizes content into Telegram's strict `MarkdownV2` format [src/free_claude_code/messaging/transcript.py:196-208](), [src/free_claude_code/messaging/rendering/telegram_markdown.py:52-54]().
* **Special Character Escaping**: Characters such as `_`, `*`, `[`, `]`, `(`, and `)` are automatically backslash-escaped [src/free_claude_code/messaging/rendering/telegram_markdown.py:11-21]().
* **Table & Image Normalization**: Tables are normalized via `normalize_gfm_tables` into fixed-width code blocks, and images are degraded into plain text links with alt-text [src/free_claude_code/messaging/rendering/telegram_markdown.py:117-138]().

Sources:
- `src/free_claude_code/messaging/limiter.py` [18-171]()
- `src/free_claude_code/messaging/delivery_failures/decision.py` [1-93]()
- `src/free_claude_code/messaging/delivery_failures/queue.py` [1-23]()
- `src/free_claude_code/messaging/transcript.py` [28-211]()
- `src/free_claude_code/messaging/rendering/telegram_markdown.py` [11-142]()
- `tests/messaging/test_limiter.py` [1-126]()
- `tests/messaging/test_delivery_failure_behavior.py` [1-162]()

---

# Page: Voice Note Transcription

# Voice Note Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smoke/lib/e2e.py](smoke/lib/e2e.py)
- [smoke/product/test_messaging_product_live.py](smoke/product/test_messaging_product_live.py)
- [src/free_claude_code/messaging/command_context.py](src/free_claude_code/messaging/command_context.py)
- [src/free_claude_code/messaging/commands.py](src/free_claude_code/messaging/commands.py)
- [src/free_claude_code/messaging/platforms/discord.py](src/free_claude_code/messaging/platforms/discord.py)
- [src/free_claude_code/messaging/platforms/ports.py](src/free_claude_code/messaging/platforms/ports.py)
- [src/free_claude_code/messaging/platforms/telegram.py](src/free_claude_code/messaging/platforms/telegram.py)
- [src/free_claude_code/messaging/platforms/voice_flow.py](src/free_claude_code/messaging/platforms/voice_flow.py)
- [src/free_claude_code/messaging/voice.py](src/free_claude_code/messaging/voice.py)
- [src/free_claude_code/messaging/workflow.py](src/free_claude_code/messaging/workflow.py)
- [tests/messaging/test_handler.py](tests/messaging/test_handler.py)
- [tests/messaging/test_handler_markdown_and_status_edges.py](tests/messaging/test_handler_markdown_and_status_edges.py)
- [tests/messaging/test_messaging.py](tests/messaging/test_messaging.py)
- [tests/messaging/test_platform_voice_flow.py](tests/messaging/test_platform_voice_flow.py)
- [tests/messaging/test_restart_reply_restore.py](tests/messaging/test_restart_reply_restore.py)
- [tests/messaging/test_tree_concurrency.py](tests/messaging/test_tree_concurrency.py)
- [tests/messaging/test_tree_processor.py](tests/messaging/test_tree_processor.py)
- [tests/messaging/test_tree_queue.py](tests/messaging/test_tree_queue.py)
- [tests/messaging/test_tree_repository.py](tests/messaging/test_tree_repository.py)
- [tests/messaging/test_voice_services.py](tests/messaging/test_voice_services.py)

</details>



The voice note transcription subsystem provides a robust pipeline for converting audio messages into text before they are processed by the Claude Code CLI or messaging workflows [src/free_claude_code/messaging/workflow.py:88-142](). This allows users on messaging platforms like Discord and Telegram to interact with the agent using voice commands. The system supports local execution via Hugging Face `transformers` (Whisper), NVIDIA Riva transcription adapters, and provides a platform-agnostic flow for handling the complete audio lifecycle, including size checks, lazy model caching, cancellation, and status updates [tests/messaging/test_platform_voice_flow.py:80-215]().

## Pipeline Overview

The transcription process is triggered when a messaging platform adapter detects an audio attachment. The pipeline follows a strict sequence of validation, local or remote transcription, and hand-off to the core message handler.

### Data Flow and Component Interaction

The following diagram illustrates how an audio file moves from a messaging platform through the `VoiceNoteFlow` to the `TranscriptionService` and `MessagingWorkflow`.

**Audio Transcription Sequence**

```mermaid
sequenceDiagram
    participant P as "MessagingPlatform"
    participant VF as "VoiceNoteFlow"
    participant TS as "TranscriptionService"
    participant W as "LocalWhisper"
    participant H as "MessagingWorkflow"

    P->>P: "DetectAudioAttachment"
    P->>VF: "handle(VoiceNoteRequest)"
    VF->>VF: "Check MAX_AUDIO_SIZE_BYTES (25MB)"
    VF->>P: "queue_send_message('Transcribing...')"
    VF->>TS: "transcribe(file_path)"
    
    TS->>TS: "_get_pipeline() [Lazy Cache]"
    TS->>W: "_load_audio()"
    W-->>TS: "Waveform (16kHz)"
    TS->>W: "pipeline(audio)"
    W-->>TS: "Transcription Result"

    TS-->>VF: "Transcribed Text"
    VF->>H: "handle_message(IncomingMessage)"
```

**Sources:**
- `tests/messaging/test_platform_voice_flow.py:80-120` (`VoiceNoteFlow` successful execution)
- `src/free_claude_code/messaging/workflow.py:88-142` (`MessagingWorkflow` initialization and message routing)

---

## Implementation Details

### Local Transcription (Whisper) & NVIDIA Riva
Transcription is managed by service adapters that support multiple backends:
1.  **Local Whisper via Transformers**: Wraps Hugging Face `transformers` pipelines for running Whisper models locally (`cpu` or `cuda`) [tests/messaging/test_platform_voice_flow.py:41-52]().
2.  **NVIDIA Riva Transcription**: Provides high-performance speech-to-text integration for enterprise or GPU-accelerated deployments.
3.  **Lazy Pipeline Caching**: Pipelines and models are loaded lazily upon the first call to `transcribe()` and cached within the service instance to prevent redundant asset loading and memory spikes [tests/messaging/test_platform_voice_flow.py:41-52]().
4.  **Model Mapping**: The system maps shorthand specifiers (e.g., `base`, `small`, `medium`) to fully qualified upstream model registry identifiers.
5.  **Audio Size Limits**: Incoming voice notes are strictly checked against a size threshold (`MAX_AUDIO_SIZE_BYTES`, fixed at 25MB) before downloading or processing to protect system resources [tests/messaging/test_platform_voice_flow.py:80-120]().

### Platform Voice Flow & Pending Registry
The `VoiceNoteFlow` and `PendingVoiceRegistry` coordinate platform-specific IO with asynchronous processing:
1.  **Status Lifecycle**: Automatically manages an immutable "Transcribing..." status message, ensuring it is dispatched before transcription begins and resolved once complete [tests/messaging/test_platform_voice_flow.py:80-120]().
2.  **Atomic Reservations**: Voice notes are reserved in a registry prior to execution to prevent duplicate processing of identical message identifiers [tests/messaging/test_platform_voice_flow.py:140-160]().
3.  **Cancellation Handling**: Supports mid-flight cancellation (e.g., via `/stop`), ensuring underlying worker tasks drain cleanly and resources are freed [tests/messaging/test_platform_voice_flow.py:162-215]().

**Sources:**
- `tests/messaging/test_platform_voice_flow.py:41-215` (`MockTranscriber`, `VoiceNoteFlow` tests)
- `src/free_claude_code/messaging/workflow.py:66-86` (`_stop_outcome` and voice cancellation coordination)

---

## Code Entity Maps

The following diagrams bridge natural language concepts to their precise code entity counterparts within the codebase.

### Natural Language to Code Mapping: Transcription Core

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserVoice["User Audio Voice Note"]
        TranscribeTask["Transcription Execution"]
    end

    subgraph "Code Entity Space"
        VNFlow["VoiceNoteFlow [voice_flow.py]"]
        TransService["TranscriptionService [transcription.py]"]
        LazyCache["_get_pipeline() [TranscriptionService]"]
        AudioLoader["_load_audio() [transcription.py]"]
    end

    UserVoice --> VNFlow
    VNFlow --> TransService
    TransService --> LazyCache
    TransService --> AudioLoader
```

**Sources:**
- `tests/messaging/test_platform_voice_flow.py:80-120` (`VoiceNoteFlow` handling)

### Natural Language to Code Mapping: Platform Integration & Registry

```mermaid
graph TD
    subgraph "Natural Language Space"
        StatusUI["'Transcribing...' Status Message"]
        CancelAction["User Stop / Cancel Command"]
    end

    subgraph "Code Entity Space"
        VoiceRegistry["PendingVoiceRegistry [voice.py]"]
        WorkflowCoord["MessagingWorkflow [workflow.py]"]
        StopOutcomeBuilder["_stop_outcome() [workflow.py]"]
    end

    StatusUI --> VoiceRegistry
    CancelAction --> WorkflowCoord
    WorkflowCoord --> StopOutcomeBuilder
```

**Sources:**
- `src/free_claude_code/messaging/workflow.py:66-86` (`_stop_outcome` implementation)
- `tests/messaging/test_platform_voice_flow.py:162-215` (Cancellation tests)

---

## Error Handling and Validation

The voice pipeline implements strict boundaries for invalid files, disabled features, and cancellation scenarios:

| Error Scenario | Logic Location | Resulting Behavior |
| :--- | :--- | :--- |
| File exceeds `MAX_AUDIO_SIZE_BYTES` (25MB) | `messaging/platforms/voice_flow.py` | Rejects file and returns `VOICE_TRANSCRIPTION_ERROR_MESSAGE` |
| Voice notes disabled | `messaging/platforms/voice_flow.py` | Replies immediately with `VOICE_DISABLED_MESSAGE` |
| Transcription runtime failure | `messaging/platforms/voice_flow.py` | Logs exception details, updates status message, and notifies user |
| User cancellation request | `messaging/voice.py` | Drains task gracefully and preserves terminal state |

**Sources:**
- `tests/messaging/test_platform_voice_flow.py:122-160` (Disabled voice and missing status ID tests)

## Configuration Summary

Voice transcription behavior is configured via platform initialization parameters and runtime flags:
- `transcriber`: An active instance of `TranscriptionService` or an NVIDIA Riva transcriber (`None` when disabled) [tests/messaging/test_platform_voice_flow.py:41-52]().
- `whisper_model`: Target Whisper model size tag (e.g., `base`, `small`, `medium`) [tests/messaging/test_platform_voice_flow.py:41-52]().
- `MAX_AUDIO_SIZE_BYTES`: Hard limit of 25,000,000 bytes for inbound audio payloads [tests/messaging/test_platform_voice_flow.py:80-120]().

**Sources:**
- `tests/messaging/test_platform_voice_flow.py:41-52` (Transcriber configuration hooks)

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smoke/README.md](smoke/README.md)
- [smoke/capabilities.py](smoke/capabilities.py)
- [smoke/features.py](smoke/features.py)
- [smoke/lib/http.py](smoke/lib/http.py)
- [smoke/prereq/test_provider_prereq_live.py](smoke/prereq/test_provider_prereq_live.py)
- [smoke/product/test_client_product_live.py](smoke/product/test_client_product_live.py)
- [smoke/product/test_provider_product_live.py](smoke/product/test_provider_product_live.py)
- [src/free_claude_code/providers/kilo/__init__.py](src/free_claude_code/providers/kilo/__init__.py)
- [src/free_claude_code/providers/kilo/models.py](src/free_claude_code/providers/kilo/models.py)
- [tests/conftest.py](tests/conftest.py)

</details>



The Free Claude Code test suite is designed to ensure zero-defect engineering and high reliability across its proxy, CLI, and messaging layers. It leverages `pytest` for execution, `uv` for environment management, and a robust mocking strategy to simulate external providers and CLI subprocesses [smoke/README.md:1-5]().

The testing infrastructure is organized into three distinct suites:
1.  **`tests/`**: Unit tests, integration tests, and structural contract tests running in standard CI.
2.  **`smoke/`**: Local-only product smoke tests that can launch subprocesses, touch real providers, and verify live integrations [smoke/README.md:1-5]().
3.  **`e2e/`**: Browser-based End-to-End automation covering the Admin UI via Playwright [smoke/README.md:5]().

### CI & Quality Gates
The project uses a multi-stage CI pipeline defined in GitHub Actions. All checks must pass before merging to `main`.

| Job ID | Tool | Purpose |
| :--- | :--- | :--- |
| **Ban suppressions** | `grep` | Blocks `# type: ignore` and legacy future annotations. |
| **ruff-format** | `ruff` | Ensures code follows the project's formatting standard. |
| **ruff-check** | `ruff` | Static analysis and linting. |
| **ty** | `ty` | Strict type checking without suppressions. |
| **pytest** | `pytest` | Executes the unit and contract test suite. |
| **playwright** | `playwright` | E2E testing of the Admin UI using Chromium. |

Sources: [smoke/README.md:1-5]()

---

### Mocking Strategy & Entity Mapping
The test suite utilizes `unittest.mock` to decouple core logic from side-effect-heavy components like the Claude Code CLI and messaging APIs.

#### Testing Entity Relationship
This diagram bridges natural language test constructs to the underlying code entities in `tests/conftest.py`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["TestRunner"]
        B["IsolatedConfigFixture"]
        C["MockCliSession"]
    end

    subgraph "Code Entity Space"
        A --> D["pytest"]
        B --> E["_isolate_managed_config"]
        C --> F["mock_cli_session"]
        
        E -.-> G["free_claude_code.config.paths"]
        F -.-> H["ManagedClaudeSessionProtocol"]
        
        I["mock_platform"] -.-> J["OutboundMessenger"]
        K["mock_cli_manager"] -.-> L["ManagedClaudeSessionManagerProtocol"]
    end
```
Sources: [tests/conftest.py:50-103](), [tests/conftest.py:176-208]()

---

### Core Infrastructure Components

#### 1. Test Fixtures & Contract Tests
The `tests/conftest.py` file defines global fixtures and isolation helpers. Key behaviors include:
*   **Environment Isolation**: The `_isolate_managed_config` fixture patches configuration paths to a temporary directory and clears the settings cache to prevent cross-test contamination [tests/conftest.py:50-103]().
*   **Provider Factories**: Pre-configured fixtures for `NvidiaNimProvider`, `OpenRouterProvider`, and local models allow for rapid testing of provider-specific logic [tests/conftest.py:121-173]().

For details, see [Test Fixtures & Contract Tests](#7.1).

#### 2. API & Provider Tests
These tests validate the FastAPI routing layer, translation of Anthropic-formatted requests into provider-specific formats, and error mapping. They use `TestClient` alongside mocked provider endpoints to verify the four-protocol matrix.

For details, see [API & Provider Tests](#7.2).

#### 3. Messaging & Harness Tests
Focuses on the complex state management required for remote agent interactions, Discord/Telegram platform adapters, and harness integrations (Claude Code, VS Code, JetBrains, Codex, dsh).

For details, see [Messaging & Harness Tests](#7.3).

#### 4. Smoke Tests & E2E Tests
The `smoke/` suite houses `SmokeConfig`, `FEATURE_INVENTORY`, and `CAPABILITY_CONTRACTS`, alongside live target runners (`FCC_LIVE_SMOKE`) for validating real provider interactions, installers, and desktop apps.

For details, see [Smoke Tests & E2E Tests](#7.4).

---

### Async Testing Patterns
Since the codebase relies heavily on asynchronous FastAPI and message streaming workflows, tests use `pytest-asyncio`, `AsyncMock`, and custom event delivery context bindings.

```mermaid
sequenceDiagram
    participant T as "pytest"
    participant M as "OutboundMessenger"
    participant H as "ClaudeMessageHandler"
    
    T->>H: "handle_message(incoming_msg)"
    H->>M: "send_message(\"Processing...\")"
    M-->>H: "return \"msg_123\""
    Note over H: "Start CLI Subprocess via mock_cli_manager"
    H->>M: "queue_edit_message(\"chat_1\", \"msg_123\", \"CLI Output...\")"
```
Sources: [tests/conftest.py:1-47](), [tests/conftest.py:203-208]()

---

### Sub-pages
*   **[Test Fixtures & Contract Tests](#7.1)** — conftest fixtures and isolation helpers; contract tests for provider catalog order, import boundaries, uv policy, smoke config/tiers, feature manifest, admin provider manifest, stream contracts, issue form versions, and offline startup.
*   **[API & Provider Tests](#7.2)** — API route tests (TestClient, error mapping, four-protocol matrix, request lifetime, auth, safe logging), provider test suites and shared support doubles, streaming/recovery tests, and history/reasoning lifecycle tests.
*   **[Messaging & Harness Tests](#7.3)** — Messaging handler/tree/limiter/voice tests and harness integration tests (Claude, Claude Desktop, VS Code chat, JetBrains ACP, Codex, dsh), plus thread diagnostics.
*   **[Smoke Tests & E2E Tests](#7.4)** — smoke/: SmokeConfig, FEATURE_INVENTORY, CAPABILITY_CONTRACTS, FCC_LIVE_SMOKE targets, server_runtime/child_process drivers, installer and desktop smoke suites, reports/skips; e2e/: Playwright Admin UI tests and artifacts.

Sources: [tests/conftest.py:1-208](), [smoke/README.md:1-35](), [smoke/features.py:1-30]()

---

# Page: Test Fixtures & Contract Tests

# Test Fixtures & Contract Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/workflows/validate-bug-report-version.yml](.github/workflows/validate-bug-report-version.yml)
- [src/free_claude_code/providers/anthropic_messages/transport.py](src/free_claude_code/providers/anthropic_messages/transport.py)
- [src/free_claude_code/providers/gemini/transport.py](src/free_claude_code/providers/gemini/transport.py)
- [src/free_claude_code/providers/openai_chat/transport.py](src/free_claude_code/providers/openai_chat/transport.py)
- [src/free_claude_code/providers/openai_responses/transport.py](src/free_claude_code/providers/openai_responses/transport.py)
- [src/free_claude_code/providers/openai_stream.py](src/free_claude_code/providers/openai_stream.py)
- [src/free_claude_code/providers/stream_failure_resolution/__init__.py](src/free_claude_code/providers/stream_failure_resolution/__init__.py)
- [src/free_claude_code/providers/stream_failure_resolution/decision.py](src/free_claude_code/providers/stream_failure_resolution/decision.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/contracts/test_admin_provider_manifest.py](tests/contracts/test_admin_provider_manifest.py)
- [tests/contracts/test_feature_manifest.py](tests/contracts/test_feature_manifest.py)
- [tests/contracts/test_import_boundaries.py](tests/contracts/test_import_boundaries.py)
- [tests/contracts/test_issue_form_version_validation.py](tests/contracts/test_issue_form_version_validation.py)
- [tests/contracts/test_issue_forms.py](tests/contracts/test_issue_forms.py)
- [tests/providers/test_sdk_stream_lifecycle.py](tests/providers/test_sdk_stream_lifecycle.py)
- [tests/providers/test_stream_failure_resolution.py](tests/providers/test_stream_failure_resolution.py)

</details>



This section details the testing infrastructure of Free Claude Code, focusing on the shared pytest fixtures defined in `tests/conftest.py` and the contract tests that enforce architectural boundaries, provider catalog integrity, import rules, stream contracts, uv policies, feature/admin manifests, and issue form versions. The suite is designed to ensure environmental isolation, mock external dependencies like messaging platforms and CLI subprocesses, and validate the consistency of the project's configuration and wire protocols.

Sources: [tests/conftest.py:1-208](), [tests/contracts/test_import_boundaries.py:1-207](), [tests/contracts/test_feature_manifest.py:1-118]()

---

## Test Fixtures & Environmental Isolation

The testing environment is strictly controlled to prevent local developer configurations (such as `.env` files or user home directories) from leaking into test execution. This is achieved through fixtures that redirect configuration paths and isolate settings.

### Environmental Control & Managed Configuration
To ensure deterministic results, `tests/conftest.py` sets default process overrides before any application code or `Settings` are resolved [tests/conftest.py:31-37](). The `_isolate_managed_config` fixture dynamically patches configuration paths (`paths.config_dir_path`, integration paths for VS Code, JetBrains, Claude Desktop, Codex, etc.) to a temporary directory (`tmp_path / ".fcc"`) and clears the global settings cache before and after every test [tests/conftest.py:49-103]().

Additionally, the `_response_delivery_context` fixture ensures that direct provider tests run inside an unreleased private response delivery context unless they target the API router [tests/conftest.py:39-46]().

### Mocking Architecture
The suite provides several high-level mocks for complex subsystems to allow unit testing of the messaging, CLI, and streaming layers without external side effects:
*   **`mock_platform`**: A `MagicMock` implementing `OutboundMessenger` that handles asynchronous message operations like `send_message` and `edit_message` [tests/conftest.py:203-208]()
*   **`mock_cli_session`**: Mocks `ManagedClaudeSessionProtocol` to simulate the Claude Code CLI subprocess, including its `start_task` async generator [tests/conftest.py:176-184]()
*   **`mock_cli_manager`**: A `MagicMock` of `ManagedClaudeSessionManagerProtocol` for managing session lifecycles, session ID registration, and process stats [tests/conftest.py:187-200]()

### Dependency Mapping: Fixtures to Entities
The following diagram illustrates how pytest fixtures bridge the gap between the testing environment and the core system port and protocol entities.

**Testing Entity Association**
```mermaid
graph TD
    subgraph "Pytest Fixture Space"
        F_PLAT["mock_platform"]
        F_CLI["mock_cli_session"]
        F_MGR["mock_cli_manager"]
        F_CFG["provider_config"]
    end

    subgraph "Code Entity Space"
        E_PLAT["OutboundMessenger"]
        E_CLI["ManagedClaudeSessionProtocol"]
        E_MGR["ManagedClaudeSessionManagerProtocol"]
        E_CFG["ProviderConfig"]
    end

    F_PLAT -- "mocks" --> E_PLAT
    F_CLI -- "mocks" --> E_CLI
    F_MGR -- "mocks" --> E_MGR
    F_CFG -- "instantiates" --> E_CFG
```
Sources: [tests/conftest.py:39-208]()

---

## Contract Testing & Architectural Boundaries

Contract tests verify that the codebase adheres to strict structural, import, and operational rules, ensuring that subsystem changes do not violate global invariants.

### Static Import Boundaries & Purity Rules
Contract tests in `tests/contracts/test_import_boundaries.py` use Python's `ast` module to statically scan package dependencies and enforce layering rules [tests/contracts/test_import_boundaries.py:1-138]():
*   **Allowed Package Dependencies**: `ALLOWED_PACKAGE_DEPENDENCIES` defines strict acyclic boundaries between packages (`config`, `core`, `application`, `messaging`, `providers`, `api`, `harnesses`, `cli`, `runtime`) [tests/contracts/test_import_boundaries.py:13-32]().
*   **API Configuration Access**: `test_api_configuration_access_goes_through_runtime` ensures that `free_claude_code.api.*` modules never directly touch low-level storage loaders (`loader`, `env_files`, `env_migrations`), requiring them to go through the async runtime port [tests/contracts/test_import_boundaries.py:141-155]().
*   **Endpoint Isolation**: `test_request_endpoint_has_no_client_or_transport_binding` ensures request endpoint definitions do not depend directly on concrete HTTP clients or transport adapters [tests/contracts/test_import_boundaries.py:158-181]().
*   **Pure Failure Classification**: `test_failure_classification_is_pure` enforces that failure classifiers do not perform I/O, log, sleep, read system clocks, or own recovery logic [tests/contracts/test_import_boundaries.py:183-207]().

### Provider Catalog & Feature Manifest Contracts
*   **Registry Completeness**: `test_provider_and_platform_registries_include_builtins` verifies that all specialized providers (e.g., `NvidiaNimProvider`, `GeminiProvider`, `DeepSeekProvider`) and `OPENAI_CHAT_PROFILES` are registered in `PROVIDER_CATALOG` and inherit from `BaseProvider` [tests/contracts/test_feature_manifest.py:67-97]().
*   **Feature Inventory Integrity**: `test_feature_inventory_is_unique_and_decision_complete` validates that every feature in `FEATURE_INVENTORY` has unique IDs, non-empty titles, skip policies, and valid pytest contract test owners [tests/contracts/test_feature_manifest.py:28-46]().

### Admin Provider Manifest Synchronization
Tests in `tests/contracts/test_admin_provider_manifest.py` guarantee that the Admin UI configuration manifest stays synchronized with the provider catalog:
*   **Remote Credentials**: `test_provider_catalog_remote_credentials_in_admin_manifest` checks that every provider defining a `credential_env` has a corresponding entry in admin `FIELD_BY_KEY` with matching settings attributes [tests/contracts/test_admin_provider_manifest.py:17-42]().
*   **Base URLs & Proxies**: `test_provider_catalog_base_urls_in_admin_manifest` and `test_provider_catalog_proxy_attrs_in_admin_manifest` confirm that base URL and proxy environment overrides are correctly exposed in the admin manifest [tests/contracts/test_admin_provider_manifest.py:45-105]().

### Stream Contracts & Lifecycle Tests
Stream contract and SDK reader tests (such as `tests/providers/test_sdk_stream_lifecycle.py`) validate that upstream wire protocols (Anthropic Messages, OpenAI Chat Completions, OpenAI Responses, Gemini) correctly handle SSE chunk parsing, ignore identifiable keepalive pings, and enforce proper cleanup and closure semantics across provider stream boundaries [tests/providers/test_sdk_stream_lifecycle.py:42-93]().

### Issue Form & Version Validation
Issue templates and GitHub workflow validators are tested via `tests/contracts/test_issue_form_version_validation.py` and `.github/workflows/validate-bug-report-version.yml`:
*   **Form Structure**: `test_bug_forms_require_description_and_post_install_diagnostics` asserts that bug report issue forms require both problem descriptions and `fcc-doctor` JSON diagnostic outputs [tests/contracts/test_issue_form_version_validation.py:60-73]().
*   **Version Parsing & Collapsing**: JavaScript parsing functions embedded in GitHub Actions workflows are tested via Node.js subprocess invocation to ensure correct extraction of semver release versions and robust markdown collapsing of doctor reports [tests/contracts/test_issue_form_version_validation.py:47-182]().

### Contract Validation Pipeline
```mermaid
graph LR
    subgraph "Contract Test Suite"
        T_IMP["test_import_boundaries.py"]
        T_FEAT["test_feature_manifest.py"]
        T_ADMIN["test_admin_provider_manifest.py"]
        T_ISSUE["test_issue_form_version_validation.py"]
    end

    subgraph "System Artifacts"
        A_PKG["Package Import Graph"]
        A_INV["FEATURE_INVENTORY & PROVIDER_CATALOG"]
        A_ADMIN["Admin FIELD_BY_KEY"]
        A_WF["validate-bug-report-version.yml"]
    end

    T_IMP -- "enforces" --> A_PKG
    T_FEAT -- "validates" --> A_INV
    T_ADMIN -- "validates" --> A_ADMIN
    T_ISSUE -- "validates" --> A_WF
```
Sources: [tests/contracts/test_import_boundaries.py:1-207](), [tests/contracts/test_feature_manifest.py:1-118](), [tests/contracts/test_admin_provider_manifest.py:1-105](), [tests/contracts/test_issue_form_version_validation.py:1-182]()

---

## Provider Fixtures & Offline Startup

To simplify integration testing across diverse backends, `conftest.py` provides pre-configured provider instances backed by a shared `provider_config` fixture [tests/conftest.py:105-173]():

*   **`nim_provider`**: Instantiates `NvidiaNimProvider` with an `immediate_admission` controller [tests/conftest.py:121-128]()
*   **`open_router_provider`**: Instantiates `OpenRouterProvider` for multi-model routing tests [tests/conftest.py:131-135]()
*   **`lmstudio_provider`**: Configured for local LLM testing against `http://localhost:1234/v1` [tests/conftest.py:138-152]()
*   **`llamacpp_provider`**: Wraps local `llama.cpp` instances via `create_openai_chat_provider` [tests/conftest.py:155-173]()

### Offline Startup Contract
The offline startup test suite ensures that the FastAPI application and background workers can successfully initialize and reach a ready state without requiring an external network connection. It verifies that lifespan bootstrap routines and provider runtime managers do not perform mandatory remote reachability checks during startup.

Sources: [tests/conftest.py:105-173]()

---

# Page: API & Provider Tests

# API & Provider Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/free_claude_code/api/inline_system_turns.py](src/free_claude_code/api/inline_system_turns.py)
- [src/free_claude_code/api/request_errors.py](src/free_claude_code/api/request_errors.py)
- [src/free_claude_code/api/request_lifetime.py](src/free_claude_code/api/request_lifetime.py)
- [src/free_claude_code/application/errors.py](src/free_claude_code/application/errors.py)
- [src/free_claude_code/core/anthropic/errors.py](src/free_claude_code/core/anthropic/errors.py)
- [src/free_claude_code/core/openai_responses/provider_input.py](src/free_claude_code/core/openai_responses/provider_input.py)
- [src/free_claude_code/core/openai_responses/provider_stream.py](src/free_claude_code/core/openai_responses/provider_stream.py)
- [src/free_claude_code/providers/history_replay.py](src/free_claude_code/providers/history_replay.py)
- [src/free_claude_code/providers/openai_chat/provider.py](src/free_claude_code/providers/openai_chat/provider.py)
- [src/free_claude_code/providers/openai_chat/reasoning_details.py](src/free_claude_code/providers/openai_chat/reasoning_details.py)
- [src/free_claude_code/providers/openai_codex/provider.py](src/free_claude_code/providers/openai_codex/provider.py)
- [src/free_claude_code/providers/openai_responses/presentation.py](src/free_claude_code/providers/openai_responses/presentation.py)
- [src/free_claude_code/providers/stream_recovery.py](src/free_claude_code/providers/stream_recovery.py)
- [tests/api/test_api.py](tests/api/test_api.py)
- [tests/api/test_execution_failure_contract.py](tests/api/test_execution_failure_contract.py)
- [tests/api/test_request_lifetime.py](tests/api/test_request_lifetime.py)
- [tests/core/anthropic/test_errors.py](tests/core/anthropic/test_errors.py)
- [tests/core/openai_responses/test_chat_request.py](tests/core/openai_responses/test_chat_request.py)
- [tests/core/openai_responses/test_provider_input.py](tests/core/openai_responses/test_provider_input.py)
- [tests/core/openai_responses/test_provider_stream.py](tests/core/openai_responses/test_provider_stream.py)
- [tests/core/test_history_replay.py](tests/core/test_history_replay.py)
- [tests/core/test_history_switching.py](tests/core/test_history_switching.py)
- [tests/providers/support.py](tests/providers/support.py)
- [tests/providers/test_cline_pass.py](tests/providers/test_cline_pass.py)
- [tests/providers/test_history_corrections.py](tests/providers/test_history_corrections.py)
- [tests/providers/test_history_transports.py](tests/providers/test_history_transports.py)
- [tests/providers/test_huggingface.py](tests/providers/test_huggingface.py)
- [tests/providers/test_kilo.py](tests/providers/test_kilo.py)
- [tests/providers/test_native_reasoning_completion.py](tests/providers/test_native_reasoning_completion.py)
- [tests/providers/test_nvidia_nim_degraded_retry.py](tests/providers/test_nvidia_nim_degraded_retry.py)
- [tests/providers/test_openai_chat_transport.py](tests/providers/test_openai_chat_transport.py)
- [tests/providers/test_openai_codex_provider.py](tests/providers/test_openai_codex_provider.py)
- [tests/providers/test_openai_compat_5xx_retry.py](tests/providers/test_openai_compat_5xx_retry.py)
- [tests/providers/test_reasoning_representation_lifecycle.py](tests/providers/test_reasoning_representation_lifecycle.py)
- [tests/providers/test_streaming_errors.py](tests/providers/test_streaming_errors.py)
- [tests/providers/test_zenmux.py](tests/providers/test_zenmux.py)

</details>



This page details the testing infrastructure for the FastAPI application layer and underlying provider implementations in `tests/api/` and `tests/providers/`. The test suites verify protocol translation, error mapping across the four-protocol matrix (`/v1/messages`, `/v1/responses`, `/v1/chat/completions`, and Gemini ingress), request lifetime management, authentication, safe logging, and streaming/recovery execution contracts.

---

## API Route Testing & TestClient Integration

API routes are tested using FastAPI's `TestClient` in `tests/api/test_api.py` and `tests/api/test_execution_failure_contract.py`. These tests isolate the API routing logic by stubbing downstream provider layers (`resolve_provider`) and exercising request validation, routing, token counting, and response headers (`request-id`, `x-request-id`).

### Request Lifetime & Execution Contracts
The `ProviderExecutor` orchestrates request lifecycles. Tests verify that request IDs flow correctly from ingress headers down to provider call scopes, and that stalled or failed streams trigger proper execution failure handling.

### Error-to-HTTP Mapping
Exceptions raised during provider execution are mapped into standard error responses carrying Anthropic or OpenAI compatible error payloads and headers (`x-should-retry`).

| Exception Type | HTTP Status | Error Type / Code |
| :--- | :--- | :--- |
| `AuthenticationError` | 401 | `authentication_error` |
| `RateLimitError` | 429 | `rate_limit_error` |
| `OverloadedError` | 529 | `overloaded_error` |
| `Timeout` / `ExecutionFailure` | 504 | `api_error` |

**API Route Test Architecture**
```mermaid
graph TD
    subgraph TestClient ["FastAPI TestClient (tests/api/test_api.py)"]
        client_post["client.post(/v1/messages)"]
    end

    subgraph AppLayer ["Application & API Routes"]
        router["api.routes / resolve_provider"]
        executor["ProviderExecutor (application/execution.py)"]
    end

    subgraph ProviderMock ["Stubbable Provider Doubles"]
        mock_prov["mock_provider.stream_messages"]
    end

    client_post --> router
    router --> executor
    executor --> mock_prov
    mock_prov -->|"StreamOutput / ExecutionFailure"| router
    router -->|"SSE / JSON Error Mapping"| client_post
```
Sources: [tests/api/test_api.py:1-135](), [tests/api/test_execution_failure_contract.py:42-108]()

---

## Four-Protocol Matrix & Request Lifetime

The test suite validates request handling across multiple ingress and wire protocols:
- **Anthropic Messages API**: `/v1/messages` handling streaming, tool calls, and reasoning content.
- **OpenAI Responses API**: `/v1/responses` stateless request conversion via `build_responses_provider_request` [src/free_claude_code/core/openai_responses/provider_input.py:41-104]().
- **OpenAI Chat Completions**: `/v1/chat/completions` compatibility and profile translations.
- **Gemini Ingress**: Native model routing and parameter mapping.

Tests verify model fallbacks, retired model ingress rewrites (e.g. mapping legacy or aliased model strings to active upstream targets), and commit barriers where partial stream contents are locked in before recovery or termination [tests/api/test_api.py:35-55]().

Sources: [tests/api/test_api.py:23-55](), [src/free_claude_code/core/openai_responses/provider_input.py:41-104]()

---

## Provider Test Suites & Shared Support Doubles

Provider test suites under `tests/providers/` use shared support doubles to simulate SDK client responses and admission control without hitting live APIs.

### Key Support Utilities
- `SDKStreamDouble`: Implements an async iterator and `close()` method to model the OpenAI SDK streaming response interface [tests/providers/support.py:70-96]().
- `immediate_admission()`: Returns a `ProviderAdmissionController` configured with zero-delay jitter and immediate concurrency/rate limit clearance for deterministic testing [tests/providers/support.py:163-178]().
- `profiled_provider()`: Constructs declarative `OpenAIChatProvider` instances using specific provider profiles [tests/providers/support.py:181-192]().

**Provider Double Integration Diagram**
```mermaid
graph TD
    test_case["test_openai_compat_5xx_retry.py"] --> prov["NvidiaNimProvider (providers/nvidia_nim/provider.py)"]
    prov --> client["AsyncOpenAI.chat.completions.create"]
    client --> sdk_double["SDKStreamDouble (tests/providers/support.py)"]
    sdk_double --> chunk_gen["sdk_chat_chunk() / ChatCompletionChunk"]
```
Sources: [tests/providers/support.py:32-192](), [tests/providers/test_openai_compat_5xx_retry.py:40-80]()

---

## Streaming & Recovery Testing

Streaming tests verify error recovery, chunk assembly, connection drops, and degraded function fallbacks.

### Retries and Upstream Failures
- **5xx / Connection Errors**: Tests verify that OpenAI-chat and NIM providers retry transient 5xx server errors (`500`, `502`, `503`, `504`) or pre-stream connection errors before raising `ExecutionFailure` [tests/providers/test_openai_compat_5xx_retry.py:38-170]().
- **Degraded Functions**: NIM provider tests validate that function deployment failures (such as `DEGRADED function cannot be invoked`) trigger provider-owned retry semantics and proper overloaded error translation [tests/providers/test_nvidia_nim_degraded_retry.py:124-206]().
- **Stream Truncation**: Tests in `tests/providers/test_streaming_errors.py` ensure that unexpected stream closure or missing terminal markers raise `TruncatedProviderStreamError` [src/free_claude_code/core/stream_recovery.py:6-8]() for recovery evaluation.

Sources: [tests/providers/test_streaming_errors.py:46-100](), [tests/providers/test_openai_compat_5xx_retry.py:38-170](), [tests/providers/test_nvidia_nim_degraded_retry.py:124-206](), [src/free_claude_code/core/stream_recovery.py:6-8]()

---

## History & Reasoning Lifecycle Tests

History replay and reasoning representation tests (`tests/providers/test_history_transports.py`) ensure that assistant reasoning blocks, encrypted reasoning content, and conversation history correctly cross SDK/HTTP boundaries and presentation layers.

- **Replay Encoding/Decoding**: Validates that reasoning signatures and cache items are preserved across multi-turn sessions.
- **Protocol Agnosticism**: Ensures history structures translate seamlessly between Anthropic messages, OpenAI responses output items, and chat completion reasoning details [tests/providers/test_history_transports.py:49-142]().

Sources: [tests/providers/test_history_transports.py:1-142]()

---

# Page: Messaging & Harness Tests

# Messaging & Harness Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/free_claude_code/cli/launchers/claude.py](src/free_claude_code/cli/launchers/claude.py)
- [src/free_claude_code/core/async_tasks.py](src/free_claude_code/core/async_tasks.py)
- [src/free_claude_code/harnesses/claude.py](src/free_claude_code/harnesses/claude.py)
- [src/free_claude_code/harnesses/claude_desktop_integration.py](src/free_claude_code/harnesses/claude_desktop_integration.py)
- [src/free_claude_code/messaging/delivery_failures/__init__.py](src/free_claude_code/messaging/delivery_failures/__init__.py)
- [src/free_claude_code/messaging/delivery_failures/decision.py](src/free_claude_code/messaging/delivery_failures/decision.py)
- [src/free_claude_code/messaging/delivery_failures/queue.py](src/free_claude_code/messaging/delivery_failures/queue.py)
- [src/free_claude_code/messaging/limiter.py](src/free_claude_code/messaging/limiter.py)
- [src/free_claude_code/messaging/platforms/telegram_io.py](src/free_claude_code/messaging/platforms/telegram_io.py)
- [tests/api/test_claude_desktop_integration.py](tests/api/test_claude_desktop_integration.py)
- [tests/cli/test_claude_launcher.py](tests/cli/test_claude_launcher.py)
- [tests/cli/test_cli.py](tests/cli/test_cli.py)
- [tests/cli/test_cli_manager_edge_cases.py](tests/cli/test_cli_manager_edge_cases.py)
- [tests/cli/test_managed_claude.py](tests/cli/test_managed_claude.py)
- [tests/harnesses/test_claude_desktop_integration.py](tests/harnesses/test_claude_desktop_integration.py)
- [tests/harnesses/test_claude_integration.py](tests/harnesses/test_claude_integration.py)
- [tests/harnesses/test_integration_refresh.py](tests/harnesses/test_integration_refresh.py)
- [tests/harnesses/test_jetbrains_acp_integration.py](tests/harnesses/test_jetbrains_acp_integration.py)
- [tests/messaging/test_delivery_failure_behavior.py](tests/messaging/test_delivery_failure_behavior.py)
- [tests/messaging/test_delivery_failures.py](tests/messaging/test_delivery_failures.py)
- [tests/messaging/test_handler.py](tests/messaging/test_handler.py)
- [tests/messaging/test_handler_markdown_and_status_edges.py](tests/messaging/test_handler_markdown_and_status_edges.py)
- [tests/messaging/test_limiter.py](tests/messaging/test_limiter.py)
- [tests/messaging/test_messaging.py](tests/messaging/test_messaging.py)
- [tests/messaging/test_restart_reply_restore.py](tests/messaging/test_restart_reply_restore.py)
- [tests/messaging/test_tree_concurrency.py](tests/messaging/test_tree_concurrency.py)
- [tests/messaging/test_tree_processor.py](tests/messaging/test_tree_processor.py)
- [tests/messaging/test_tree_queue.py](tests/messaging/test_tree_queue.py)
- [tests/messaging/test_tree_repository.py](tests/messaging/test_tree_repository.py)
- [tests/runtime/test_integration_startup.py](tests/runtime/test_integration_startup.py)
- [tests/runtime/test_vscode_chat_sync.py](tests/runtime/test_vscode_chat_sync.py)
- [tests/test_thread_diagnostics.py](tests/test_thread_diagnostics.py)

</details>



This section details the testing infrastructure for the messaging subsystem and harness integrations. It covers tests for the `MessagingWorkflow`, tree-based conversation models, rate limiters, voice pipelines, and cross-platform agent harnesses (Claude Code, Claude Desktop, VS Code chat, JetBrains ACP, Codex, and `dsh`), alongside runtime thread diagnostics.

## Overview of Messaging & Harness Tests

The testing suite ensures that asynchronous messaging pipelines and local harness integrations maintain reliability under high concurrency, strict rate limits, and multi-agent environment mutations.

Key testing pillars include:
1. **Messaging Subsystem**: Validation of `MessageTree` persistence, `MessagingRateLimiter` sliding windows, compaction semantics, and Telegram/Discord platform adapters [tests/messaging/test_handler.py:1-125](), [tests/messaging/test_limiter.py:13-94]().
2. **Harness Integrations**: Lifecycle validation for Claude Code launchers, VS Code chat sync, Claude Desktop configuration gates, JetBrains ACP server maps, and Codex app server states [tests/cli/test_managed_claude.py:43-123](), [tests/runtime/test_integration_startup.py:88-167](), [tests/harnesses/test_claude_integration.py:20-55]().
3. **Thread Diagnostics**: Monitoring asynchronous execution and dumping stack traces on slow test runs without interrupting execution [tests/test_thread_diagnostics.py:13-51]().

Sources: [tests/messaging/test_handler.py:1-125](), [tests/messaging/test_limiter.py:13-94](), [tests/cli/test_managed_claude.py:43-123](), [tests/runtime/test_integration_startup.py:88-167](), [tests/test_thread_diagnostics.py:13-51]()

---

## Conversation Model & Node Tests

The `MessageTree` acts as the source of truth for conversational branching across messaging platforms. Unit tests verify that node lifecycle states transition correctly from pending claims to execution and completion [tests/messaging/test_handler.py:53-80]().

### State Transitions & Serialization
Nodes track state via the `MessageState` enum (`PENDING`, `IN_PROGRESS`, `COMPLETED`, `ERROR`) [tests/messaging/test_handler.py:104-125](). Tests confirm that user prompts and status message IDs are properly recorded in session stores for global clearing and restart reconciliation [tests/messaging/test_handler.py:128-156]().

**Data Flow: Messaging Turn Intake & Tree Binding**
```mermaid
graph TD
    UserMsg[""Incoming Message (Platform)""] --> Workflow[""MessagingWorkflow.handle_message()""]
    Workflow --> Intake[""TurnIntake._get_initial_status()""]
    Intake --> Claim[""NodeClaim (TreeIdentity)""]
    Claim --> Queue[""TreeQueueManager""]
    Queue --> Session[""ManagedClaudeSession""]
```
Sources: [tests/messaging/test_handler.py:53-156]()

---

## Tree Queue, Limiter & Concurrency Tests

The `MessagingRateLimiter` and `TreeQueueManager` coordinate message bursts, task deduplication, and platform rate limit compliance [tests/messaging/test_limiter.py:13-35]().

### Rate Limiting & Compaction
* **Independency**: Individual messaging runtimes receive independent rate limiter instances with distinct rate limits and windows [tests/messaging/test_limiter.py:38-55]().
* **Compaction**: Queued edits sharing the same `dedup_key` deliver only the latest payload, while all associated futures resolve to the result of the final execution [tests/messaging/test_limiter.py:76-126]().
* **Platform Rate Limits**: Typing errors such as `PlatformRateLimited` correctly pause the worker for the requested `retry_after` duration, whereas plain flood wording does not trigger a pause [tests/messaging/test_limiter.py:128-169]().

Sources: [tests/messaging/test_limiter.py:13-169]()

---

## Platform Integration & Handler Tests

Integration tests validate command parsing, global stop broadcasting, and markdown formatting across messaging platforms.

### Command Execution
* **Global Stop**: Standalone `/stop` commands cancel all active tasks across single or cross-chat scopes and report aggregated metrics without duplicate confirmation messages [tests/messaging/test_handler.py:187-225]().
* **Markdown Rendering**: Telegram MarkdownV2 rendering handles headings, code blocks, bold/italic text, and inline tables by mapping structures safely into fixed-width code blocks [tests/messaging/test_handler_markdown_and_status_edges.py:63-143]().

**Entity Mapping: Messaging Pipeline to Natural Language**
```mermaid
graph LR
    subgraph "Natural Language Space"
        NLUser[""/stop Command""]
        NLBot[""Cancelled X active requests""]
    end

    subgraph "Code Entity Space"
        CEHandler[""MessagingWorkflow.handle_message()""]
        CEStop[""MessagingWorkflow.stop_all_tasks()""]
        CEPlatform[""MessagingPlatform.queue_send_message()""]
    end

    NLUser --> CEHandler
    CEHandler --> CEStop
    CEStop --> CEPlatform
    CEPlatform --> NLBot
```
Sources: [tests/messaging/test_handler.py:187-225](), [tests/messaging/test_handler_markdown_and_status_edges.py:63-143]()

---

## Harness Integration Tests

Harness tests cover the installation, configuration sync, and environment variable injections for IDE extensions and desktop clients.

### Claude Code & VS Code Integration
Tests ensure that updating VS Code settings preserves user global state (`.claude.json`), isolates onboarding completion flags, and injects gateway environment variables [tests/harnesses/test_claude_integration.py:20-82](). The proxy injects variables such as `ANTHROPIC_BASE_URL`, `ANTHROPIC_AUTH_TOKEN`, and suppresses non-essential traffic [tests/cli/test_managed_claude.py:47-88]().

### Claude Desktop & JetBrains ACP
* **Claude Desktop**: Validates pending Windows data migrations, unmanaged policy boundaries (`check_unmanaged`), and configuration library writes (`_Library`) [src/free_claude_code/harnesses/claude_desktop_integration.py:60-145](), [tests/harnesses/test_claude_desktop_integration.py:20-126]().
* **JetBrains ACP**: Tests server startup refreshes, failed discovery handlings, and explicit disconnection procedures [tests/runtime/test_integration_startup.py:88-127]().

**Entity Mapping: IDE & Desktop Harness to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentStart[""User launches Claude Desktop / VS Code Chat""]
    end

    subgraph "Code Entity Space"
        DesktopConfig[""claude_desktop_integration.configure()""]
        VSCodeConfig[""claude_integration.configure()""]
        JetBrainsSync[""RuntimeIntegrationService""]
        AppRuntime[""ApplicationRuntime.start()""]
    end

    AgentStart --> AppRuntime
    AppRuntime --> DesktopConfig
    AppRuntime --> VSCodeConfig
    AppRuntime --> JetBrainsSync
```
Sources: [tests/cli/test_managed_claude.py:47-88](), [src/free_claude_code/harnesses/claude_desktop_integration.py:60-145](), [tests/harnesses/test_claude_integration.py:20-82](), [tests/runtime/test_integration_startup.py:88-127]()

---

## Thread Diagnostics & Runtime Health Tests

To prevent hangs during asynchronous test executions, the test infrastructure provides thread diagnostic plugins [tests/test_thread_diagnostics.py:10-51]().

### Diagnostic Dump Mechanics
* **Timeouts**: The `dump_threads_after` context manager monitors test duration against `thread_dump_timeout` thresholds [tests/test_thread_diagnostics.py:23-47]().
* **Non-Interruption**: If a test takes longer than expected, stack traces for all active threads are dumped to stderr without aborting or interfering with the primary test process flow [tests/test_thread_diagnostics.py:99-125]().

Sources: [tests/test_thread_diagnostics.py:10-125]()

---

# Page: Smoke Tests & E2E Tests

# Smoke Tests & E2E Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/artifacts.py](e2e/artifacts.py)
- [e2e/test_connected_accounts.py](e2e/test_connected_accounts.py)
- [e2e/test_provider_modals.py](e2e/test_provider_modals.py)
- [scripts/check_version_policy.py](scripts/check_version_policy.py)
- [scripts/publish_release.py](scripts/publish_release.py)
- [scripts/validate_release.py](scripts/validate_release.py)
- [smoke/README.md](smoke/README.md)
- [smoke/capabilities.py](smoke/capabilities.py)
- [smoke/conftest.py](smoke/conftest.py)
- [smoke/features.py](smoke/features.py)
- [smoke/lib/child_process.py](smoke/lib/child_process.py)
- [smoke/lib/claude_cli_matrix.py](smoke/lib/claude_cli_matrix.py)
- [smoke/lib/http.py](smoke/lib/http.py)
- [smoke/lib/report.py](smoke/lib/report.py)
- [smoke/lib/server.py](smoke/lib/server.py)
- [smoke/lib/server_runtime.py](smoke/lib/server_runtime.py)
- [smoke/lib/skips.py](smoke/lib/skips.py)
- [smoke/prereq/test_cli_prereq_live.py](smoke/prereq/test_cli_prereq_live.py)
- [smoke/prereq/test_provider_prereq_live.py](smoke/prereq/test_provider_prereq_live.py)
- [smoke/product/test_cli_package_product_live.py](smoke/product/test_cli_package_product_live.py)
- [smoke/product/test_client_product_live.py](smoke/product/test_client_product_live.py)
- [smoke/product/test_config_extensibility_product_live.py](smoke/product/test_config_extensibility_product_live.py)
- [smoke/product/test_provider_product_live.py](smoke/product/test_provider_product_live.py)
- [src/free_claude_code/cli/entrypoints.py](src/free_claude_code/cli/entrypoints.py)
- [src/free_claude_code/providers/cloudflare/client.py](src/free_claude_code/providers/cloudflare/client.py)
- [src/free_claude_code/providers/kilo/__init__.py](src/free_claude_code/providers/kilo/__init__.py)
- [src/free_claude_code/providers/kilo/models.py](src/free_claude_code/providers/kilo/models.py)
- [src/free_claude_code/providers/openai_chat/behavior.py](src/free_claude_code/providers/openai_chat/behavior.py)
- [tests/contracts/test_nvidia_nim_cli_matrix.py](tests/contracts/test_nvidia_nim_cli_matrix.py)
- [tests/contracts/test_smoke_child_process.py](tests/contracts/test_smoke_child_process.py)
- [tests/contracts/test_smoke_server_isolation.py](tests/contracts/test_smoke_server_isolation.py)
- [tests/contracts/test_smoke_tiers.py](tests/contracts/test_smoke_tiers.py)
- [tests/providers/test_cloudflare.py](tests/providers/test_cloudflare.py)
- [tests/scripts/test_publish_release.py](tests/scripts/test_publish_release.py)
- [tests/scripts/test_release_package.py](tests/scripts/test_release_package.py)
- [tests/scripts/test_release_workflow.py](tests/scripts/test_release_workflow.py)
- [tests/scripts/test_version_policy.py](tests/scripts/test_version_policy.py)
- [tests/test_browser_artifacts.py](tests/test_browser_artifacts.py)

</details>



The testing infrastructure for Free Claude Code is divided into two primary domains: hermetic unit and contract tests located in `tests/`, and side-effect-prone, live product testing located in `smoke/` and Playwright-based browser tests in `e2e/`. The `smoke/` suite is local-only, capable of spawning subprocesses, contacting real upstream providers, interacting with local model servers (Ollama, LM Studio, llama.cpp), and validating CLI harnesses [smoke/README.md:1-5]().

---

## 1. Smoke Suite Architecture & `SmokeConfig`

The smoke suite is structured under `smoke/` with a taxonomy that clearly separates prerequisites from complex user-facing scenarios [smoke/README.md:7-16]():
*   `smoke/installers/`: Isolated checks for installers, uninstaller scripts, and harness lifecycles with simulated downloads [smoke/README.md:9-10]().
*   `smoke/prereq/`: Liveness checks verifying that routes, auth, CLI executables, and provider pings are functional [smoke/README.md:11-13]().
*   `smoke/product/`: End-to-end product scenarios driving real features [smoke/README.md:14-15]().
*   `smoke/features.py`: The canonical feature mapping source-of-truth [smoke/README.md:16-17]().

Execution is guarded by the `SmokeConfig` class, which manages runtime settings, worker identifiers, timeout configurations, and test targets [smoke/lib/config.py:163-193](). Tests require `FCC_LIVE_SMOKE=1` to run live providers or subprocesses; otherwise, they record skip entries [smoke/README.md:21-28]().

```mermaid
graph TD
    subgraph "Smoke Harness"
        [pytest_run] --> ["SmokeConfig.load()"]
        ["SmokeConfig.load()"] --> [TargetFilter]
        [TargetFilter] --> ["SmokeServerDriver.run()"]
    end

    subgraph "System Under Test SUT"
        ["SmokeServerDriver.run()"] --> ["fcc-server (Subprocess)"]
        ["fcc-server (Subprocess)"] --> ["ApplicationRuntime"]
        ["ApplicationRuntime"] --> ["FastAPI App"]
    end

    subgraph "Drivers"
        [TestLogic] --> ["ConversationDriver"]
        ["ConversationDriver"] --> ["ClientProtocolDriver"]
        ["ClientProtocolDriver"] -- "HTTP Requests" --> ["FastAPI App"]
    end

    subgraph "External"
        ["FastAPI App"] -- "Upstream API" --> [RealProviders]
    end
```
Sources: [smoke/README.md:21-41](), [smoke/lib/config.py:163-193](), [smoke/lib/e2e.py:22-26]()

---

## 2. Feature Inventories & Capability Contracts

The suite enforces public feature coverage through explicit data structures defined in `smoke/features.py` and `smoke/capabilities.py`.

### Feature Coverage
`FeatureCoverage` links user-facing feature IDs to specific pytest contract tests, prerequisite liveness checks, product E2E scenarios, and required environment variables [smoke/features.py:12-23](). For instance, `zero_cost_provider_access` maps test suites under `tests/providers/` to `test_provider_text_multiturn_e2e` [smoke/features.py:54-62]().

### Capability Contracts
`CapabilityContract` records subfeature boundaries, owning modules, input/output schemas, failure modes, and test bindings [smoke/capabilities.py:12-23](). This protects system contracts during internal refactoring across packages like `free_claude_code.api.routes` and `free_claude_code.application.routing` [smoke/capabilities.py:45-164]().

Sources: [smoke/features.py:1-706](), [smoke/capabilities.py:1-730]()

---

## 3. Drivers, Server Runtime, & Child Process Execution

Smoke tests interact with the system via specialized driver classes and runtime utilities:
*   `SmokeServerDriver`: Spawns and supervises an isolated background `fcc-server` instance using `cmd_fcc_server()` [tests/contracts/test_smoke_child_process.py:99-104](), managing environment injection and clean shutdown [smoke/lib/server.py]().
*   `server_runtime.py`: Implements the entrypoint logic used by subprocesses to boot the server programmatically [tests/contracts/test_smoke_child_process.py:99-104]().
*   `child_process.py`: Provides helper functions like `run_captured_text()` to execute subprocesses with captured streams and timeouts [smoke/lib/child_process.py]().
*   `ConversationDriver`: Simplifies streaming conversations and assertion gathering over HTTP [smoke/lib/e2e.py]().

Sources: [smoke/lib/server.py](), [smoke/lib/server_runtime.py](), [smoke/lib/child_process.py](), [smoke/lib/e2e.py](), [tests/contracts/test_smoke_child_process.py:99-104]()

---

## 4. Provider & Client Smoke Targets & CLI Matrices

Smoke targets are grouped by subsystem (`api`, `auth`, `cli`, `clients`, `config`, `extensibility`, `messaging`, `providers`, `tools`, `rate_limit`, etc.) [smoke/README.md:95-110](). 

### Specialized CLI Matrices
Specialized product suites test the Claude CLI against third-party backends:
*   `nvidia_nim_cli`: Runs feature probes across NVIDIA NIM models [smoke/README.md:115]().
*   `openrouter_free_cli`: Validates free-tier models on OpenRouter [smoke/README.md:117]().

Test execution captures stdout/stderr, records token evidence, and classifies outcomes into categories such as `passed`, `product_failure`, `upstream_unavailable`, or `missing_env` [tests/contracts/test_nvidia_nim_cli_matrix.py:39-81]().

Sources: [smoke/README.md:91-121](), [smoke/product/test_provider_product_live.py](), [smoke/product/test_client_product_live.py](), [tests/contracts/test_nvidia_nim_cli_matrix.py:39-200]()

---

## 5. E2E Playwright Tests & Artifacts (`e2e/`)

The `e2e/` directory contains browser-based Playwright tests targeting the Admin UI and connected account workflows. These tests verify state persistence, token management, and administrative configurations [e2e/test_connected_accounts.py]().

```mermaid
graph LR
    subgraph "Browser (admin.js)"
        [UI_Save_Button] -- "onclick" --> ["api('/admin/api/config/apply')"]
    end

    subgraph "FastAPI Server (admin_routes.py)"
        ["api('/admin/api/config/apply')"] -- "calls" --> ["services.admin.apply_admin_config"]
    end

    subgraph "Persistence Layer (persistence.py)"
        ["services.admin.apply_admin_config"] --> ["prepare_admin_update()"]
        ["prepare_admin_update()"] --> ["target_values_with_updates()"]
        ["target_values_with_updates()"] --> ["commit_prepared_admin_update()"]
        ["commit_prepared_admin_update()"] --> ["atomic_write_managed_config()"]
    end

    subgraph "FileSystem"
        ["atomic_write_managed_config()"] -- "writes" --> [".fcc/.env"]
    end
```
Sources: [e2e/test_connected_accounts.py:1-482](), [src/free_claude_code/api/admin_routes.py:113-126](), [src/free_claude_code/config/admin/persistence.py:137-171]()

---

## 6. Key Test Classes & Functions

| Class / Function | Role | File Path |
| :--- | :--- | :--- |
| `SmokeConfig` | Manages environment-derived smoke test configuration and target filters. | [smoke/lib/config.py:163-193]() |
| `SmokeServerDriver` | Controls background `fcc-server` lifecycle during live testing. | [smoke/lib/e2e.py:22-26]() |
| `ConversationDriver` | Encapsulates request payload transmission and SSE stream collection. | [smoke/lib/e2e.py:22-26]() |
| `FeatureCoverage` | Dataclass defining public feature inventory bindings. | [smoke/features.py:12-23]() |
| `CapabilityContract` | Defines subfeature contracts and owning module mappings. | [smoke/capabilities.py:12-23]() |
| `run_claude_cli` | Executes the Claude Code CLI against the smoke proxy with captured output. | [smoke/lib/claude_cli_matrix.py:70-138]() |
| `prepare_admin_update` | Validates submitted Admin UI changes against configuration schema rules. | [src/free_claude_code/config/admin/persistence.py:137-161]() |

Sources: [smoke/lib/config.py:163-193](), [smoke/lib/e2e.py:22-26](), [smoke/features.py:12-23](), [smoke/capabilities.py:12-23](), [smoke/lib/claude_cli_matrix.py:70-138](), [src/free_claude_code/config/admin/persistence.py:137-161]()

---

# Page: Development & CI/CD

# Development & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/ci-environment/action.yml](.github/actions/ci-environment/action.yml)
- [.github/workflows/post-merge.yml](.github/workflows/post-merge.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/version-policy.yml](.github/workflows/version-policy.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/ci.ps1](scripts/ci.ps1)
- [scripts/ci.sh](scripts/ci.sh)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/update/fcc-update](scripts/update/fcc-update)
- [scripts/update/fcc-update.cmd](scripts/update/fcc-update.cmd)
- [smoke/installers/test_installers.py](smoke/installers/test_installers.py)
- [tests/contracts/test_uv_policy.py](tests/contracts/test_uv_policy.py)
- [tests/scripts/test_ci_scripts.py](tests/scripts/test_ci_scripts.py)

</details>



This parent page provides a high-level overview of the development environment requirements, automated CI/CD pipeline, code quality standards, and logging architecture for `free-claude-code`. The project relies on a zero-defect engineering philosophy enforced via strict static analysis, managed Python environments, and sharded workflows.

For detailed breakdowns, refer to the child pages:
- [CI Pipeline, Sharding & Releases](#8.1)
- [Code Quality & Architectural Constraints](#8.2)
- [Logging & Tracing](#8.3)

---

## Development Environment

The project standardizes on Python 3.14 and utilizes `astral-sh/uv` for package management, dependency locking, and managed Python runtime execution [CONTRIBUTING.md:21-29](), [tests/contracts/test_uv_policy.py:4-23]().

### Prerequisites and Setup
- **Python 3.14**: Required runtime version specified in `pyproject.toml` and enforced by `uv` [CONTRIBUTING.md:58-58]().
- **uv**: Minimum required version constraints are validated via contract tests and CI scripts [tests/contracts/test_uv_policy.py:134-151]().
- **Initialization**: Developers clone the repository and run commands via `uv run` to ensure isolation [CONTRIBUTING.md:21-29](). Local verification replicates GitHub Actions checks using `scripts/ci.sh` or `scripts/ci.ps1` [CONTRIBUTING.md:33-42]().

**Sources:** [CONTRIBUTING.md:21-29](), [tests/contracts/test_uv_policy.py:134-151]()

---

## CI Pipeline, Sharding & Releases

The automated CI pipeline runs on GitHub Actions (.github/workflows/tests.yml) and executes a multi-stage quality check sequence including suppression bans, formatting checks, static analysis via `ty`, and sharded `pytest` and Playwright suites [CONTRIBUTING.md:33-54](). 

Sharding for test suites is dynamically generated using `scripts/ci_shards.py` and timed via `scripts/ci_timings.py` [.github/workflows/tests.yml:95-113](). Releases and version enforcement are governed by `.github/workflows/post-merge.yml` and `.github/workflows/version-policy.yml` [.github/workflows/post-merge.yml:80-111](), [.github/workflows/version-policy.yml:16-49]().

For detailed workflows, sharding matrices, local execution scripts, and release protocols, see **[CI Pipeline, Sharding & Releases](#8.1)**.

**Title: Development Tooling & Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        D1["AGENTS.mdDirectives"]
        D2["ZeroDefectPhilosophy"]
        D3["VersioningProtocol"]
    end

    subgraph "CodeEntitySpace"
        P1["pyproject_toml[pyproject.toml]"]
        P2["ci_environment[.github/actions/ci-environment/action.yml]"]
        P3["tests_workflow[.github/workflows/tests.yml]"]
        P4["ci_shards_script[scripts/ci_shards.py]"]
    end

    subgraph "ExecutionLayer"
        T1["ruff_format[scripts/ci.sh]"]
        T2["ty_check[scripts/ci.sh]"]
        T3["pytest_shards[scripts/ci_shards.py]"]
        T4["version_policy[.github/workflows/version-policy.yml]"]
    end

    D1 -->|DefinesConstraints| P3
    D2 -->|Enforces| T1
    D3 -->|Bumps| P1
    P1 -->|Configures| T2
    P2 -->|RestoresManagedPython| P3
    P4 -->|AllocatesShards| T3
```
**Sources:** [.github/workflows/tests.yml:79-113](), [.github/workflows/version-policy.yml:46-49](), [scripts/ci.sh:1-222](), [tests/contracts/test_uv_policy.py:1-51]()

---

## Code Quality & Architectural Constraints

The repository enforces strict coding standards and import boundaries as documented in `AGENTS.md` and `CONTRIBUTING.md`. Key policies include:
- **No Suppressions**: `# type: ignore` and `# ty: ignore` comments are explicitly banned [.github/workflows/tests.yml:41-47]().
- **Native Annotations**: Target Python 3.14 native lazy annotations without importing `from __future__ import annotations` [CONTRIBUTING.md:58-58]().
- **Versioning Protocol**: Production file updates require appropriate semver change prefixes (`patch:`, `minor:`, `major:`) in pull request titles [CONTRIBUTING.md:13-18]().

For detailed encapsulation rules, DRY protocol requirements, and import boundaries, see **[Code Quality & Architectural Constraints](#8.2)**.

**Sources:** [.github/workflows/tests.yml:41-47](), [CONTRIBUTING.md:13-58]()

---

## Logging & Tracing

Observability across the application is handled via `loguru` configured centrally in the codebase, integrated with uvicorn server logging, and bridged to `pytest` via `caplog`. Privacy flags such as `log_raw_api_payloads` and `log_raw_sse_events` control sensitive payload inspection.

For configuration details, structured tracing helpers in `core/`, and credential masking rules, see **[Logging & Tracing](#8.3)**.

**Title: CI/CD Workflow & Sharding Hierarchy**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["BranchProtectionRules"]
        NL2["LocalVerification"]
        NL3["DependencyCaching"]
    end

    subgraph "CodeEntitySpace"
        W_TESTS["tests_yml[.github/workflows/tests.yml]"]
        W_POST["post_merge_yml[.github/workflows/post-merge.yml]"]
        S_CI["ci_script[scripts/ci.sh]"]
        T_UV["uv_policy_test[tests/contracts/test_uv_policy.py]"]
    end

    subgraph "ToolingAndExecution"
        UV["setup_uv[.github/actions/ci-environment/action.yml]"]
        ACT["github_cache[actions/cache]"]
        RUN["github_runner[actions/runner]"]
    end

    NL1 --> W_TESTS
    NL2 --> S_CI
    NL3 --> W_POST
    W_TESTS -->|Restores| ACT
    W_POST -->|Saves| ACT
    W_TESTS -->|Uses| UV
    T_UV -->|Validates| W_TESTS
    RUN --> W_TESTS
```
**Sources:** [.github/workflows/tests.yml:1-136](), [.github/workflows/post-merge.yml:23-80](), [tests/contracts/test_uv_policy.py:1-51]()

---

# Page: CI Pipeline, Sharding & Releases

# CI Pipeline, Sharding & Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/ci-environment/action.yml](.github/actions/ci-environment/action.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/post-merge.yml](.github/workflows/post-merge.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/version-policy.yml](.github/workflows/version-policy.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [e2e/artifacts.py](e2e/artifacts.py)
- [e2e/test_api_key_lists.py](e2e/test_api_key_lists.py)
- [e2e/test_connected_accounts.py](e2e/test_connected_accounts.py)
- [e2e/test_provider_modals.py](e2e/test_provider_modals.py)
- [scripts/check_version_policy.py](scripts/check_version_policy.py)
- [scripts/ci.ps1](scripts/ci.ps1)
- [scripts/ci.sh](scripts/ci.sh)
- [scripts/ci_shards.py](scripts/ci_shards.py)
- [scripts/ci_timings.py](scripts/ci_timings.py)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/publish_release.py](scripts/publish_release.py)
- [scripts/update/fcc-update](scripts/update/fcc-update)
- [scripts/update/fcc-update.cmd](scripts/update/fcc-update.cmd)
- [scripts/validate_release.py](scripts/validate_release.py)
- [smoke/installers/test_installers.py](smoke/installers/test_installers.py)
- [tests/cli/test_server_autostart.py](tests/cli/test_server_autostart.py)
- [tests/contracts/test_uv_policy.py](tests/contracts/test_uv_policy.py)
- [tests/scripts/test_ci_scripts.py](tests/scripts/test_ci_scripts.py)
- [tests/scripts/test_ci_shard_partition.py](tests/scripts/test_ci_shard_partition.py)
- [tests/scripts/test_ci_shard_workflow.py](tests/scripts/test_ci_shard_workflow.py)
- [tests/scripts/test_ci_shards.py](tests/scripts/test_ci_shards.py)
- [tests/scripts/test_ci_timings.py](tests/scripts/test_ci_timings.py)
- [tests/scripts/test_publish_release.py](tests/scripts/test_publish_release.py)
- [tests/scripts/test_release_package.py](tests/scripts/test_release_package.py)
- [tests/scripts/test_release_workflow.py](tests/scripts/test_release_workflow.py)
- [tests/scripts/test_version_policy.py](tests/scripts/test_version_policy.py)
- [tests/test_browser_artifacts.py](tests/test_browser_artifacts.py)

</details>



## Purpose and Scope

This page documents the continuous integration (CI), local verification scripts, test sharding algorithms, release orchestration pipelines, and version enforcement policies for `free-claude-code`. The subsystem ensures architectural constraints are statically verified, dependencies are deterministically synchronized using `uv`, test suites are parallelized across cross-platform shards using historical execution timings, and releases are automatically verified and published upon merging to `main`.

Sources:
- [.github/workflows/tests.yml:1-323]()
- [.github/workflows/post-merge.yml:1-111]()
- [CONTRIBUTING.md:33-42]()

---

## GitHub Workflows

The repository uses three primary GitHub Actions workflow specifications located under `.github/workflows/`:
1. **CI (`tests.yml`)**: Triggered on every `pull_request` [.github/workflows/tests.yml:21-23](). Enforces static code quality, type checking via `ty`, ban-suppression checks, test shard generation, and distributed execution of `pytest` and `playwright` suites across Linux, Windows, and macOS [.github/workflows/tests.yml:29-189]().
2. **Post Merge (`post-merge.yml`)**: Triggered on pushes to `main` or manual workflow dispatch [.github/workflows/post-merge.yml:8-15](). Warms cross-platform dependency caches [.github/workflows/post-merge.yml:23-79]() and executes `scripts.publish_release` on macOS [.github/workflows/post-merge.yml:80-111]().
3. **Version Policy (`version-policy.yml`)**: Triggered on pull request lifecycle events (including `edited` and `synchronize`) [.github/workflows/tests.yml:63-72]() to validate pull request title prefixes against semantic versioning policies.

```mermaid
graph TD
    PR["Pull Request Event"] --> CI["CI Workflow .github/workflows/tests.yml"]
    PR --> VP["Version Policy Workflow .github/workflows/version-policy.yml"]
    Push["Push to main / Dispatch"] --> PM["Post-Merge Workflow .github/workflows/post-merge.yml"]
    
    CI --> NS["no-suppressions-or-legacy-annotations"]
    CI --> QL["quality (ruff-format, ruff-check, ty)"]
    CI --> PS["prepare-shards (scripts/ci_shards.py)"]
    PS --> TS["pytest-shards & playwright-shards"]
    
    VP --> CVP["scripts/check_version_policy.py"]
    
    PM --> WDC["warm-dependency-cache"]
    PM --> PUB["publish (scripts/publish_release.py)"]

    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class CI,PM,VP,NS,QL,PS,TS,CVP,WDC,PUB codeEntity;
```

Title: "Workflow Execution Architecture"

Sources:
- [.github/workflows/tests.yml:1-189]()
- [.github/workflows/post-merge.yml:1-111]()
- [tests/scripts/test_release_workflow.py:21-91]()

---

## The CI Environment Composite Action

The `.github/actions/ci-environment/action.yml` composite action establishes a standardized execution environment for all pipeline jobs. It executes the following initialization sequence:
1. **Canonical Git Tag Fetching**: Clones the repository history and fetches canonical tags while ignoring local divergent tags [.github/workflows/tests.yml:66-70](), [.github/workflows/post-merge.yml:41-44](), [tests/scripts/test_release_workflow.py:113-164]().
2. **Toolchain Identity Resolution**: Parses `pyproject.toml` to extract exact Python version constraints (`requires-python`) and `uv` minimum versions [tests/contracts/test_uv_policy.py:37-84]().
3. **Managed Python Setup**: Configures `uv` to use `UV_PYTHON_PREFERENCE=only-managed` [tests/contracts/test_uv_policy.py:172-178]() with isolated runner temporary directories.
4. **Dependency Synchronization**: Restores or synchronizes locked dependencies via `uv sync --locked` [post-merge.yml:71]().

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions Runner"
    participant Action as ".github/actions/ci-environment/action.yml"
    participant UV as "astral-sh/setup-uv"
    participant Git as "Git Repository"

    GH->>Action: "Execute composite action"
    Action->>Git: "Fetch canonical git tags & history"
    Action->>UV: "Install and bootstrap uv toolchain"
    Action->>Action: "Resolve pyproject.toml toolchain pin"
    Action->>GH: "Export python-version, uv-version, cache paths"

    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class GH,Action,UV,Git codeEntity;
```

Title: "CI Environment Initialization Sequence"

Sources:
- [.github/actions/ci-environment/action.yml:1-100]()
- [tests/contracts/test_uv_policy.py:37-178]()

---

## Local CI Script Wrappers

To mirror GitHub Actions locally before submitting pull requests, developers use `scripts/ci.sh` (POSIX) and `scripts/ci.ps1` (PowerShell) [CONTRIBUTING.md:33-42](). These scripts orchestrate:
- Code formatting checks via `uv run ruff format --check` [.github/workflows/tests.yml:59-60]().
- Static linting via `uv run ruff check` [.github/workflows/tests.yml:61-62]().
- Type checking via `uv run ty check` [.github/workflows/tests.yml:63-64]().
- Test execution via `uv run pytest` [.github/workflows/tests.yml:162-169]().

```mermaid
graph LR
    Dev["Developer Workstation"] --> ScriptOS{"Platform?"}
    ScriptOS -->|macOS/Linux| CISh["scripts/ci.sh"]
    ScriptOS -->|Windows| CIPs["scripts/ci.ps1"]
    
    CISh --> RuffF["uv run ruff format --check"]
    CISh --> RuffC["uv run ruff check"]
    CISh --> TyCheck["uv run ty check"]
    CISh --> PyTest["uv run pytest"]

    CIPs --> RuffF
    CIPs --> RuffC
    CIPs --> TyCheck
    CIPs --> PyTest

    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class CISh,CIPs,RuffF,RuffC,TyCheck,PyTest codeEntity;
```

Title: "Local CI Verification Path"

Sources:
- [CONTRIBUTING.md:33-42]()
- [scripts/ci.sh:1-100]()
- [scripts/ci.ps1:1-100]()

---

## Test Sharding & Timing Intelligence

Test suites are parallelized across runner nodes using `scripts/ci_shards.py` and `scripts/ci_timings.py` [.github/workflows/tests.yml:95-172](). 

- **Matrix Generation (`scripts/ci_shards.py`)**: Computes parallel shard counts per OS environment based on environment variables like `CI_PYTEST_LINUX_SHARDS` [.github/workflows/tests.yml:11-16]().
- **Duration-Based Splitting (`scripts/ci_timings.py`)**: Manages baseline timing artifacts (`ci-timings-input-v1`) and feeds historical durations into `pytest-shard` using `--splitting-algorithm=least_duration` [.github/workflows/tests.yml:166]().

| Environment | OS Runner | Pytest Shards | Playwright Shards |
| :--- | :--- | :--- | :--- |
| Linux | `ubuntu-latest` | 3 [.github/workflows/tests.yml:11]() | 3 [.github/workflows/tests.yml:14]() |
| Windows | `windows-latest` | 3 [.github/workflows/tests.yml:12]() | 3 [.github/workflows/tests.yml:15]() |
| macOS | `macos-latest` | 2 [.github/workflows/tests.yml:13]() | 3 [.github/workflows/tests.yml:16]() |

Sources:
- [scripts/ci_shards.py:1-53]()
- [scripts/ci_timings.py:1-150]()
- [.github/workflows/tests.yml:11-189]()

---

## Release Automation & Version Policy Guardrails

Publishing and validation are governed by dedicated scripts in `scripts/`:
- **`scripts/check_version_policy.py`**: Validates pull request titles for required semantic release prefixes (`patch:`, `minor:`, `major:`) when production files (`assets/`, `scripts/`, `src/`, `pyproject.toml`, `uv.lock`) are modified [CONTRIBUTING.md:15-17]().
- **`scripts/validate_release.py`**: Ensures release artifacts comply with package constraints and version integrity rules prior to distribution.
- **`scripts/publish_release.py`**: Calculates repository versions post-merge, tags releases in Git, builds distributions, and publishes packages to PyPI and GitHub Releases [.github/workflows/post-merge.yml:110-111]().

```mermaid
graph TD
    PRMerge["PR Merged to main"] --> PostMerge[".github/workflows/post-merge.yml"]
    PostMerge --> PubScript["scripts/publish_release.py"]
    PubScript --> ValRel["scripts/validate_release.py"]
    ValRel --> PyPI["Publish to PyPI"]
    ValRel --> GHRelease["Publish GitHub Release"]

    PROpen["Pull Request Opened/Updated"] --> VersionPolicyWorkflow[".github/workflows/version-policy.yml"]
    VersionPolicyWorkflow --> CheckVP["scripts/check_version_policy.py"]
    CheckVP --> TitleCheck{"Valid Prefix (patch/minor/major)?ing"}
    TitleCheck -->|No| Fail["Fail PR Check"]
    TitleCheck -->|Yes| Pass["Pass PR Check"]

    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class PostMerge,PubScript,ValRel,PyPI,GHRelease,VersionPolicyWorkflow,CheckVP codeEntity;
```

Title: "Release and Version Policy Data Flow"

Sources:
- [scripts/publish_release.py:1-100]()
- [scripts/validate_release.py:1-100]()
- [scripts/check_version_policy.py:1-100]()
- [.github/workflows/post-merge.yml:80-111]()

---

## Dependabot Configuration

Automated dependency updates are configured via `.github/dependabot.yml` [.github/dependabot.yml:1-16](). It monitors two distinct package ecosystems:
1. **`uv` ecosystem (`directory: "/"`)**: Automatically checks for Python dependency updates on a daily schedule, grouping all dependency updates under `patch` commit message prefixes [.github/dependabot.yml:3-12]().
2. **`github-actions` ecosystem**: Scans workflow action references daily for security and version updates [.github/dependabot.yml:13-16]().

Sources:
- [.github/dependabot.yml:1-16]()

---

# Page: Code Quality & Architectural Constraints

# Code Quality & Architectural Constraints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/ci-environment/action.yml](.github/actions/ci-environment/action.yml)
- [.github/workflows/post-merge.yml](.github/workflows/post-merge.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/version-policy.yml](.github/workflows/version-policy.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/update/fcc-update](scripts/update/fcc-update)
- [scripts/update/fcc-update.cmd](scripts/update/fcc-update.cmd)
- [smoke/installers/test_installers.py](smoke/installers/test_installers.py)
- [src/free_claude_code/providers/anthropic_messages/transport.py](src/free_claude_code/providers/anthropic_messages/transport.py)
- [src/free_claude_code/providers/gemini/transport.py](src/free_claude_code/providers/gemini/transport.py)
- [src/free_claude_code/providers/openai_chat/transport.py](src/free_claude_code/providers/openai_chat/transport.py)
- [src/free_claude_code/providers/openai_responses/transport.py](src/free_claude_code/providers/openai_responses/transport.py)
- [src/free_claude_code/providers/openai_stream.py](src/free_claude_code/providers/openai_stream.py)
- [src/free_claude_code/providers/stream_failure_resolution/__init__.py](src/free_claude_code/providers/stream_failure_resolution/__init__.py)
- [src/free_claude_code/providers/stream_failure_resolution/decision.py](src/free_claude_code/providers/stream_failure_resolution/decision.py)
- [tests/contracts/test_import_boundaries.py](tests/contracts/test_import_boundaries.py)
- [tests/contracts/test_uv_policy.py](tests/contracts/test_uv_policy.py)
- [tests/providers/test_sdk_stream_lifecycle.py](tests/providers/test_sdk_stream_lifecycle.py)
- [tests/providers/test_stream_failure_resolution.py](tests/providers/test_stream_failure_resolution.py)

</details>



This wiki page outlines the engineering standards, architectural directives, and code quality requirements for the **Free Claude Code** project [.github/workflows/tests.yml:29-47]() [tests/contracts/test_import_boundaries.py:1-32](). These constraints are codified in `AGENTS.md` and `CLAUDE.md` and are strictly enforced by the project's CI/CD pipeline to ensure a zero-defect, maintainable codebase [.github/workflows/tests.yml:29-47]().

---

## 1. Core Engineering Philosophy & CI Pipeline

The project follows a **zero-defect engineering philosophy** that prioritizes root-cause analysis over symptomatic fixes and favors minimalist, modular code. Every contribution is expected to be test-driven and architecturally sound [.github/workflows/tests.yml:29-47]().

The project employs a mandatory verification process defined in [.github/workflows/tests.yml:29-64]() that must pass before any code can be merged:
1. **Ban Suppressions & Legacy Annotations**: A custom check that fails if any `# type: ignore`, `# ty: ignore`, or `from __future__ import annotations` strings are found in Python files [.github/workflows/tests.yml:41-47]().
2. **Format Check**: Verification via `uv run --locked ruff format --check` [.github/workflows/tests.yml:59-60]().
3. **Style Check**: Linting via `uv run --locked ruff check` [.github/workflows/tests.yml:61-62]().
4. **Type Check**: Static analysis via `uv run --locked ty check` [.github/workflows/tests.yml:63-64]().
5. **Test Suite**: Execution of unit and integration test shards via `pytest` [.github/workflows/tests.yml:124-180]().
6. **E2E Suite**: Deterministic Admin UI interactions via Playwright sharding [.github/workflows/tests.yml:181-189]().

Sources: [.github/workflows/tests.yml:29-189](), [tests/contracts/test_import_boundaries.py:1-32]()

---

## 2. Architectural Constraints & Patterns

### DRY Principles & Module Boundaries
To eliminate duplication, common logic is extracted into shared packages. Strict import boundaries are enforced by contract tests to prevent circular dependencies and maintain layer isolation [tests/contracts/test_import_boundaries.py:13-32]().
* **Neutral Core**: Shared protocol logic resides in neutral core packages [tests/contracts/test_import_boundaries.py:14-15]().
* **Provider Isolation**: Individual providers must maintain clean module boundaries and avoid importing from competing provider implementations [tests/contracts/test_import_boundaries.py:18-18]().
* **Import Policy**: The project strictly bans `# type: ignore`, `# ty: ignore`, and `from __future__ import annotations` [.github/workflows/tests.yml:41-47](). Developers must use **Python native lazy annotations** and fix circular boundaries by moving shared types to neutral owners rather than using stringized annotations [.github/workflows/tests.yml:41-47]().

### Accessor-Over-Assignment Pattern
Direct manipulation of internal state from external classes is prohibited to maintain encapsulation.
* **Constraint**: Use accessor methods (e.g., specific state setters) instead of direct `_attribute` assignment from outside the class.

### O(n) String Building & Performance
The codebase prioritizes performance through specific implementation patterns:
* **String Building**: For loops involving string construction, use list accumulation followed by `.join()` instead of `+=` to avoid $O(n^2)$ complexity.
* **Initialization**: Environment variables and configuration settings must be cached at initialization rather than read repeatedly during runtime loops.

Sources: [.github/workflows/tests.yml:41-47](), [tests/contracts/test_import_boundaries.py:13-32]()

---

## 3. Import Boundary Ownership Rules & Facades

Import dependency rules are strictly validated by contract checks [tests/contracts/test_import_boundaries.py:13-32](). The allowed package dependencies define a strict directed acyclic graph across layers:

```mermaid
graph TD
    cfg["config"] --> core["core"]
    app["application"] --> cfg
    app --> core
    msg["messaging"] --> core
    prov["providers"] --> app
    prov --> cfg
    prov --> core
    api["api"] --> app
    api --> cfg
    api --> core
    harnesses["harnesses"] --> app
    harnesses --> cfg
    harnesses --> core
    cli["cli"] --> app
    cli --> cfg
    cli --> core
    cli --> harnesses
    runtime["runtime"] --> api
    runtime --> app
    runtime --> cli
    runtime --> cfg
    runtime --> core
    runtime --> harnesses
    runtime --> msg
    runtime --> prov

    style core stroke-dasharray: 5 5
```
*Figure 1: Import dependency model defined across layers [tests/contracts/test_import_boundaries.py:13-32]().*

Certain complex packages expose clean **facade-only boundaries** [tests/contracts/test_import_boundaries.py:51-62]() to restrict internal module leaks, ensuring callers interact only with documented entrypoints.

Sources: [tests/contracts/test_import_boundaries.py:13-62]()

---

## 4. Data Flow & Entity Mapping

### Request Pipeline: Policy Enforcement
This diagram shows how architectural constraints (DRY, Provider-specific configuration) are applied when a request moves from the API through the Application layer to an upstream provider.

```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["ClientMessageRequest"]
        FAIL["UpstreamProviderError"]
    end

    subgraph "Code Entity Space"
        M_HAND["free_claude_code.api.handlers.messages"]
        P_EXEC["free_claude_code.application.execution.ProviderExecutor"]
        CORE_FAIL["free_claude_code.core.failures.ExecutionFailure"]
        NIM_PROV["free_claude_code.providers.nvidia_nim.NvidiaNimProvider"]
        NIM_SET["free_claude_code.config.nim_settings.NimSettings"]
    end

    REQ -->|"Validates"| M_HAND
    M_HAND -->|"Orchestrates"| P_EXEC
    P_EXEC -->|"Executes"| NIM_PROV
    NIM_SET -->|"Injected into"| NIM_PROV
    NIM_PROV -->|"Classifies"| CORE_FAIL
    CORE_FAIL -->|"Propagated to"| M_HAND

    style CORE_FAIL stroke-dasharray: 5 5
```
*Figure 2: Mapping natural language request processing to code entities [tests/contracts/test_import_boundaries.py:13-32]().*

Sources: [tests/contracts/test_import_boundaries.py:13-32]()

### CI Enforcement: Zero-Defect Pipeline
This diagram maps architectural mandates to specific static analysis and workflow checks.

```mermaid
graph LR
    subgraph "Architectural Mandate"
        ZD["ZeroDefectPhilosophy"]
        NTI["NoTypeIgnoresOrLegacyAnnotations"]
    end

    subgraph "Code Entity Space"
        GREP["bash.grep_no_suppressions"]
        RUFF_F["ruff.format_check"]
        TY["ty.check"]
        PYTEST["pytest.run"]
    end

    ZD --> RUFF_F
    ZD --> PYTEST
    NTI --> GREP
    NTI --> TY

    style ZD stroke-dasharray: 5 5
```
*Figure 3: CI pipeline enforcement mapping [.github/workflows/tests.yml:29-64]().*

Sources: [.github/workflows/tests.yml:29-64]()

---

## 5. Semver Versioning Protocol & Production Files

The project follows a strict versioning protocol for the `main` branch. Any commit touching a **production file** must include a corresponding semantic version bump in `pyproject.toml`.

### Production File Scopes
Production files include components related to runtime execution, core packaging, and installation surfaces:
* Core package sources under `src/free_claude_code/` (excluding tests or smoke suites)
* Installation bootstrap scripts (`scripts/install.sh`, `scripts/install.ps1`)
* Package metadata and lock files (`pyproject.toml`, `uv.lock`)

Sources: [.github/workflows/tests.yml:1-10](), [tests/contracts/test_uv_policy.py:86-93]()

---

## 6. Technical Standards Summary

| Constraint | Implementation Requirement | Reference |
| :--- | :--- | :--- |
| **Python Version** | Python 3.14 stable (via `uv`) | [tests/contracts/test_uv_policy.py:86-93]() |
| **Type Safety** | Static analysis via `ty check`; suppressions banned | [.github/workflows/tests.yml:41-64]() |
| **Annotations** | Native lazy annotations; `from __future__` banned | [.github/workflows/tests.yml:41-47]() |
| **Performance** | List accumulation for $O(n)$ string building | [tests/contracts/test_import_boundaries.py:1-32]() |
| **Encapsulation** | Accessor methods required over direct assignment | [tests/contracts/test_import_boundaries.py:13-32]() |
| **Import Policy** | Strict layer boundaries enforced by contract tests | [tests/contracts/test_import_boundaries.py:13-32]() |

Sources: [.github/workflows/tests.yml:41-64](), [tests/contracts/test_import_boundaries.py:13-32](), [tests/contracts/test_uv_policy.py:86-93]()

---

# Page: Logging & Tracing

# Logging & Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/free_claude_code/api/app.py](src/free_claude_code/api/app.py)
- [src/free_claude_code/api/request_outcomes.py](src/free_claude_code/api/request_outcomes.py)
- [src/free_claude_code/api/response_streams.py](src/free_claude_code/api/response_streams.py)
- [src/free_claude_code/cli/commands.py](src/free_claude_code/cli/commands.py)
- [src/free_claude_code/cli/uvicorn_server.py](src/free_claude_code/cli/uvicorn_server.py)
- [src/free_claude_code/config/logging_config.py](src/free_claude_code/config/logging_config.py)
- [src/free_claude_code/core/anthropic/stream_contracts.py](src/free_claude_code/core/anthropic/stream_contracts.py)
- [src/free_claude_code/core/anthropic/streaming/decoder.py](src/free_claude_code/core/anthropic/streaming/decoder.py)
- [src/free_claude_code/core/request_outcomes.py](src/free_claude_code/core/request_outcomes.py)
- [src/free_claude_code/core/trace.py](src/free_claude_code/core/trace.py)
- [src/free_claude_code/runtime/asgi.py](src/free_claude_code/runtime/asgi.py)
- [tests/api/test_request_outcomes.py](tests/api/test_request_outcomes.py)
- [tests/api/test_response_streams.py](tests/api/test_response_streams.py)
- [tests/cli/test_entrypoints.py](tests/cli/test_entrypoints.py)
- [tests/cli/test_progressive_launch.py](tests/cli/test_progressive_launch.py)
- [tests/cli/test_server_logging.py](tests/cli/test_server_logging.py)
- [tests/cli/test_server_shutdown.py](tests/cli/test_server_shutdown.py)
- [tests/config/test_logging_config.py](tests/config/test_logging_config.py)
- [tests/core/anthropic/test_sse_decoder.py](tests/core/anthropic/test_sse_decoder.py)
- [tests/core/test_trace.py](tests/core/test_trace.py)

</details>



This page details the structured logging and tracing architecture of Free Claude Code. It covers the Loguru setup in `src/free_claude_code/config/logging_config.py` [src/free_claude_code/config/logging_config.py:1-7](), structured helpers and sanitization in `src/free_claude_code/core/trace.py` [src/free_claude_code/core/trace.py:1-7](), Uvicorn log integration, request outcomes, and testing fixtures.

---

## 1. Loguru Setup & Stdlib Interception (`config/logging_config`)

The logging infrastructure is centralized in `src/free_claude_code/config/logging_config.py`. It replaces standard library logging handlers with Loguru, serializing every log entry into a JSON line file sink (`~/.fcc/logs/server.log` by default) [src/free_claude_code/config/logging_config.py:1-7]().

### Configuration & Idempotency
`configure_logging()` initializes or updates the active logging configuration. It is designed to be idempotent: repeated calls with identical paths, levels, and third-party verbosity settings are skipped [src/free_claude_code/config/logging_config.py:83-112](). When paths or levels change, only the file sink is replaced without truncating existing files [src/free_claude_code/config/logging_config.py:126-134](). The file sink is added via `_add_file_sink()` with built-in rotation (`50 MB`) and retention (`5` files) [src/free_claude_code/config/logging_config.py:68-80]().

### Stdlib Interception (`InterceptHandler`)
To capture log records emitted by third-party libraries (e.g., `uvicorn`, `fastapi`, `httpx`), `InterceptHandler` inherits from `logging.Handler` and redirects standard library records into `loguru.logger` [src/free_claude_code/config/logging_config.py:32-60](). It uses thread-local recursion guards to prevent deadlocks when Loguru internal events trigger stdlib logging [src/free_claude_code/config/logging_config.py:35-43]().

Noisy third-party loggers are managed via `_set_third_party_levels()`, capping libraries like `openai`, `httpx`, `httpcore`, and `telegram` at `WARNING` unless `verbose_third_party` is enabled [src/free_claude_code/config/logging_config.py:21-30](), [src/free_claude_code/config/logging_config.py:62-66]().

**Diagram: Log Unification and Serialization Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NLS1["DeveloperLogMessage"]
        NLS2["ThirdPartyLibraryEvent"]
    end

    subgraph "Code_Entity_Space"
        A["loguru.logger"]
        B["logging.root"]
        C["InterceptHandler"]
        D["_add_file_sink"]
        E["configure_logging"]
        F["server.log"]
    end

    NLS1 --> A
    NLS2 --> B
    B --> C
    C --> A
    E --> D
    D --> A
    A --> F
```
**Sources:** [src/free_claude_code/config/logging_config.py:21-125]()

---

## 2. Structured Tracing & Credential Masking (`core/trace`)

Detailed execution paths, prompt chunks, and stream lifecycles are handled via structured helpers in `src/free_claude_code/core/trace.py` [src/free_claude_code/core/trace.py:1-7]().

### Trace Payloads & Lazy Evaluation
`trace_event()` emits `DEBUG`-level log entries containing structured metadata under `record.extra.trace_payload` (`TRACE_PAYLOAD_BINDING`) [src/free_claude_code/core/trace.py:24-94](). By leveraging Loguru's lazy evaluation (`logger.opt(lazy=True)`), expensive field factories and sanitization steps are skipped entirely when the active log level is set to `INFO` [src/free_claude_code/core/trace.py:81-94](), [tests/core/test_trace.py:80-89]().

### Credential Sanitization
To prevent sensitive information from appearing in trace files, `sanitize_trace_value()` recursively traverses dictionaries, lists, and tuples [src/free_claude_code/core/trace.py:47-69](). Any dictionary key matching `_SECRET_VALUE_KEYS` (e.g., `authorization`, `x-api-key`, `api_key`, `token`, `nvidia-api-key`) or ending with suffixes like `_api_key` or `_secret_key` has its value replaced with `"<redacted>"` [src/free_claude_code/core/trace.py:26-66]().

**Diagram: Structured Trace Sanitization Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NLS3["RawApiPayloadWithSecrets"]
    end

    subgraph "Code_Entity_Space"
        A["trace_event"]
        B["sanitize_trace_value"]
        C["_SECRET_VALUE_KEYS"]
        D["loguru.logger"]
        E["record.extra.trace_payload"]
    end

    NLS3 --> A
    A --> B
    B --> C
    B --> D
    D --> E
```
**Sources:** [src/free_claude_code/core/trace.py:26-94]()

### Async Stream Tracking
`traced_async_stream()` wraps asynchronous token and event generators [src/free_claude_code/core/trace.py:135-225](). It tracks chunk counts, accumulated byte sizes, cancellation events, exception groups, and standard exceptions, emitting completion or interruption trace events in the `finally` block while ensuring stream inputs are closed via `close_stream_input()` [src/free_claude_code/core/trace.py:97-118](), [src/free_claude_code/core/trace.py:146-225]().

**Sources:** [src/free_claude_code/core/trace.py:97-225]()

---

## 3. Uvicorn Integration & Server Logging

The application integrates with Uvicorn via `RuntimeServer` and `ServerSupervisor` [src/free_claude_code/cli/commands.py:133-149](), [src/free_claude_code/cli/uvicorn_server.py](). When supervised servers start up, log contexts bind runtime-specific identifiers such as `instance_id` to attribute ASGI access and error logs to the exact server generation [tests/cli/test_server_logging.py:26-52]().

Console logging outputs can be toggled depending on whether the process runs as an interactive CLI command (`fcc-server`) or a background desktop application (`fcc-desktop`), while the file sink retains complete JSON-serialized output [tests/cli/test_server_logging.py:86-142]().

**Sources:** [src/free_claude_code/cli/commands.py:133-149](), [tests/cli/test_server_logging.py:26-142]()

---

## 4. Request Outcomes & Error Logging

FastAPI request handling integrates tracing and outcome tracking across middlewares and exception handlers [src/free_claude_code/api/app.py:51-161]().

* **Validation Failures:** `RequestValidationError` handlers summarize request bodies using `summarize_request_validation_body()` and log structured `server.request.validation_failed` trace events without exposing secret values [src/free_claude_code/api/app.py:104-127]().
* **Response Cleanup:** `ManagedStreamingResponse` logs failures during body closure or resource release via `_log_response_cleanup_failure()` [src/free_claude_code/api/response_streams.py:59-168]().
* **General Exceptions:** Unhandled exceptions bind HTTP metadata (method, path, request ID, client session ID) before emitting structured error payloads [src/free_claude_code/api/app.py:162-204]().

**Sources:** [src/free_claude_code/api/app.py:51-204](), [src/free_claude_code/api/response_streams.py:59-168]()

---

## 5. Testing Infrastructure & Loguru Bridge

Because Loguru operates outside the Python standard library logging hierarchy by default, test suites that rely on `pytest`'s built-in `caplog` fixture require explicit bridging [tests/config/test_logging_config.py:17-25](). Loguru sinks can be configured temporarily with `configure_logging(..., force=True)` inside temporary directories (`tmp_path`) to assert on native JSON record keys, exception chains, traceback serialization, and credential redaction without side effects on global logging states [tests/config/test_logging_config.py:27-103]().

**Sources:** [tests/config/test_logging_config.py:17-103]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [smoke/README.md](smoke/README.md)
- [smoke/capabilities.py](smoke/capabilities.py)
- [smoke/features.py](smoke/features.py)
- [smoke/lib/config.py](smoke/lib/config.py)
- [smoke/lib/http.py](smoke/lib/http.py)
- [smoke/prereq/test_provider_prereq_live.py](smoke/prereq/test_provider_prereq_live.py)
- [smoke/product/test_client_product_live.py](smoke/product/test_client_product_live.py)
- [smoke/product/test_provider_product_live.py](smoke/product/test_provider_product_live.py)
- [src/free_claude_code/config/admin/provider_manifest.py](src/free_claude_code/config/admin/provider_manifest.py)
- [src/free_claude_code/config/constants.py](src/free_claude_code/config/constants.py)
- [src/free_claude_code/config/provider_catalog.py](src/free_claude_code/config/provider_catalog.py)
- [src/free_claude_code/config/settings.py](src/free_claude_code/config/settings.py)
- [src/free_claude_code/providers/kilo/__init__.py](src/free_claude_code/providers/kilo/__init__.py)
- [src/free_claude_code/providers/kilo/models.py](src/free_claude_code/providers/kilo/models.py)
- [src/free_claude_code/providers/openai_chat/profiles.py](src/free_claude_code/providers/openai_chat/profiles.py)
- [tests/contracts/test_provider_catalog_order.py](tests/contracts/test_provider_catalog_order.py)
- [tests/contracts/test_smoke_config.py](tests/contracts/test_smoke_config.py)
- [tests/providers/test_provider_runtime.py](tests/providers/test_provider_runtime.py)
- [uv.lock](uv.lock)

</details>



This page provides definitions for codebase-specific terms, architectural concepts, and domain-specific abbreviations used throughout the Free Claude Code (FCC) proxy. It serves as a technical reference for onboarding engineers to understand how high-level concepts map to specific code entities.

## Core System Concepts

### FCC (Free Claude Code)
The project name and root namespace for the codebase. It functions as a local proxy connecting coding agents to OpenAI-compatible AI providers while maintaining the Anthropic wire protocol [README.md:1-20]().

### ApplicationRuntime
The process composition root and lifecycle manager. It handles the startup and shutdown sequences of all major subsystems, including the FastAPI server, provider runtimes, and messaging bridges [pyproject.toml:46-60]().

### ProviderRuntimeManager & Generation Leases
The mechanism for hot-reloading configuration without dropping active streams.
*   **ProviderRuntimeGeneration**: A snapshot of provider instances for a specific configuration state [tests/providers/test_provider_runtime.py:70-76]().
*   **Generation Lease**: When a request starts, it "leases" the current generation. If the config changes, a new generation is created for new requests, but the old generation persists until all active leases (streaming responses) are released [tests/providers/test_provider_runtime.py:70-76]().

Sources: [pyproject.toml:46-60](), [tests/providers/test_provider_runtime.py:70-76]().

### ProviderExecutor & Attempt Loop
*   **ProviderExecutor**: The application-layer component that orchestrates execution across providers.
*   **Attempt Loop**: The retry and fallback mechanism managed during request execution, handling credential exhaustion, rate limits, and transient provider disconnects.

Sources: [tests/providers/test_provider_runtime.py:49-51]().

### ModelRouter & Model Tiers
Maps abstract Anthropic model tiers to specific provider model references.
*   **Model Tiers**: Fable, Opus, Sonnet, and Haiku [README.md:31-31]().
*   **Implementation**: Resolves model fallbacks and `provider_model_ref` entries configured via settings [src/free_claude_code/config/settings.py:60-128]().

Sources: [README.md:31-31](), [src/free_claude_code/config/settings.py:60-128]().

### ProviderAdmissionController
A concurrency and rate-limiting bulkhead. It manages attempt scopes and handles recovery episodes when a provider returns transient errors or rate-limit violations [tests/providers/test_provider_runtime.py:49-51]().

Sources: [tests/providers/test_provider_runtime.py:49-51]().

### OpenAIChatProfile
A declarative system for defining transport behavior for OpenAI-compatible backends. It includes reasoning encoders, quirk handling, and model listing specifications [src/free_claude_code/providers/openai_chat/profiles.py:115-132]().

Sources: [src/free_claude_code/providers/openai_chat/profiles.py:115-132]().

### ReasoningPolicy, ReasoningEffort, & ReasoningReplayMode
*   **ReasoningPolicy**: Defines how thinking blocks should be handled (extracted, passed through, or hidden) [src/free_claude_code/providers/openai_chat/profiles.py:10-13]().
*   **ReasoningEffort**: Granular preference levels controlling model reasoning depth [src/free_claude_code/providers/openai_chat/profiles.py:13-13]().
*   **ReasoningReplayMode**: Defines how reasoning history is serialized and replayed across multi-turn requests [src/free_claude_code/providers/openai_chat/profiles.py:10-10]().

Sources: [src/free_claude_code/providers/openai_chat/profiles.py:10-13]().

### Commit Barrier & Stream Failure Resolution
*   **Commit Barrier**: The point in the request lifecycle where the proxy begins streaming the response body to the client. Once crossed, HTTP status codes and headers are committed.
*   **Stream Failure Resolution**: Policies governing recovery and continuation when a stream terminates unexpectedly mid-way.

Sources: [src/free_claude_code/providers/openai_chat/profiles.py:115-132]().

---

## Messaging & Remote Agent Terms

### ManagedClaudeSession
A wrapper around a CLI subprocess (like `fcc-claude`). It manages the lifecycle, PID tracking, and event streaming for a single agent conversation [pyproject.toml:49-60]().

Sources: [pyproject.toml:49-60]().

### MessageTree, MessageNode, & TreeQueueManager
The data structures used by the messaging bridge to maintain conversation context across platforms like Discord and Telegram.
*   **MessageNode**: Represents a single message in a tree, tracking state.
*   **TreeQueueManager**: Manages concurrency and ordering of message processing within a conversation tree.

Sources: [pyproject.toml:24-25]().

---

## Infrastructure, Testing, & Configuration

### RTK (Runtime Toolkit) & Headroom
Optional token optimization layers that reduce terminal-output and prompt token usage by stripping unnecessary syntax or pattern noise [README.md:38-38]().

Sources: [README.md:38-38]().

### SmokeConfig, FeatureCoverage, & CapabilityContract
*   **SmokeConfig**: Configuration container for the smoke test suite, defining targets and the provider matrix [smoke/lib/config.py:175-188]().
*   **CapabilityContract**: Deterministic checks ensuring upstream providers satisfy required feature sets (streaming, tool calls, images) [smoke/README.md:14-16]().

Sources: [smoke/lib/config.py:175-188](), [smoke/README.md:14-16]().

### Managed Env & Locked Field
*   **Managed Env**: The configuration persistence layer managed via the Admin UI.
*   **Locked Field**: Settings fields overridden or locked by explicit environment variables present at startup [src/free_claude_code/config/settings.py:60-69]().

Sources: [src/free_claude_code/config/settings.py:60-69]().

### Provider Model Ref & Wire API
*   **Provider Model Ref**: The full string identifier for a model prefixed by provider type (e.g., `nvidia_nim/nvidia/nemotron-3-ultra-550b-a55b`) [src/free_claude_code/config/settings.py:47-58]().
*   **Wire API**: The Anthropic-compatible or OpenAI-compatible HTTP interfaces exposed by the proxy [README.md:32-32]().

Sources: [README.md:32-32](), [src/free_claude_code/config/settings.py:47-58]().

---

## Technical Mapping: Natural Language to Code Entity

### Request Lifecycle Mapping
This diagram maps high-level request handling concepts to code entities in the execution and routing layers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["Incoming API Request"]
        LEASE["Get Generation Lease"]
        ROUT["Route to Tier (Sonnet/Haiku)"]
        EXEC["Execute Attempt Loop"]
    end

    subgraph "Code Entity Space"
        M_REQ["MessagesRequest [src/free_claude_code/core/anthropic/models.py]"]
        P_GEN["ProviderRuntime [src/free_claude_code/providers/runtime/__init__.py]"]
        M_ROUTER["ModelRouter [src/free_claude_code/config/settings.py]"]
        P_EXEC["ProviderExecutor [src/free_claude_code/providers/admission.py]"]
    end

    REQ --> M_REQ
    M_REQ --> P_GEN
    P_GEN --> M_ROUTER
    M_ROUTER --> P_EXEC

    P_EXEC -.-> ROUT
    P_GEN -.-> LEASE
```
Sources: [src/free_claude_code/config/settings.py:60-128](), [src/free_claude_code/providers/openai_chat/profiles.py:115-132]().

### Configuration & Provider Mapping
This diagram maps provider configuration and runtime discovery concepts to implementation classes.

```mermaid
graph LR
    subgraph "Natural Language Space"
        DESC["Provider Catalog Descriptor"]
        PROF["OpenAI Chat Profile"]
        CONF["Validated Settings"]
    end

    subgraph "Code Entity Space"
        P_DESC["ProviderDescriptor [src/free_claude_code/config/provider_catalog.py]"]
        O_PROF["OpenAIChatProfile [src/free_claude_code/providers/openai_chat/profiles.py]"]
        S_CONF["Settings [src/free_claude_code/config/settings.py]"]
    end

    CONF --- S_CONF
    S_CONF --> P_DESC
    P_DESC --> O_PROF
```
Sources: [src/free_claude_code/config/provider_catalog.py:115-134](), [src/free_claude_code/config/settings.py:60-69](), [src/free_claude_code/providers/openai_chat/profiles.py:115-132]().

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Provider Model Ref** | The full string identifier for a model (e.g., `nvidia_nim/nvidia/nemotron-3-ultra-550b-a55b`). | [src/free_claude_code/config/settings.py:47-58]() |
| **Connected Account** | A provider authentication method using a user's existing login/session rather than a static API key. | [src/free_claude_code/config/provider_catalog.py:108-114]() |
| **Wire API** | The Anthropic-compatible or OpenAI-compatible HTTP interface exposed by the proxy. | [README.md:32-32]() |
| **Reasoning Encoder** | Logic that translates Anthropic `thinking` requests into provider-specific fields like `reasoning_effort`. | [src/free_claude_code/providers/openai_chat/profiles.py:115-132]() |
| **Managed Env** | The environment configuration schema managed by settings validation. | [src/free_claude_code/config/settings.py:60-69]() |
| **Capability Contract** | A suite of tests ensuring a provider supports required features like `tools` or `images`. | [smoke/lib/config.py:175-188]() |

Sources: [README.md:32-32](), [src/free_claude_code/config/settings.py:47-69](), [src/free_claude_code/config/provider_catalog.py:108-114](), [src/free_claude_code/providers/openai_chat/profiles.py:115-132](), [smoke/lib/config.py:175-188]().