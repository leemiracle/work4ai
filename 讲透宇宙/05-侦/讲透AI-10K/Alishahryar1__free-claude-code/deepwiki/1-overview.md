<!-- source: DeepWiki mcp.deepwiki.com · repo Alishahryar1/free-claude-code · page 1 Overview · fetched 2026-11-19 -->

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

