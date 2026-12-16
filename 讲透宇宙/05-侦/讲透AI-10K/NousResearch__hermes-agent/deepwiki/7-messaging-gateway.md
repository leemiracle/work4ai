<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-agent · page 7 Messaging Gateway · fetched 2026-11-19 -->

# Messaging Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/auxiliary_client.py](agent/auxiliary_client.py)
- [cli-config.yaml.example](cli-config.yaml.example)
- [cli.py](cli.py)
- [gateway/run.py](gateway/run.py)
- [gateway/slash_commands.py](gateway/slash_commands.py)
- [hermes_cli/cli_commands_mixin.py](hermes_cli/cli_commands_mixin.py)
- [hermes_cli/commands.py](hermes_cli/commands.py)
- [hermes_cli/commands_platforms.py](hermes_cli/commands_platforms.py)
- [hermes_cli/config.py](hermes_cli/config.py)
- [hermes_cli/config_defaults.py](hermes_cli/config_defaults.py)
- [hermes_cli/main.py](hermes_cli/main.py)
- [hermes_cli/setup.py](hermes_cli/setup.py)
- [run_agent.py](run_agent.py)
- [tests/agent/test_auxiliary_client.py](tests/agent/test_auxiliary_client.py)
- [tests/hermes_cli/test_commands.py](tests/hermes_cli/test_commands.py)
- [tests/hermes_cli/test_commands_bundle_catalog_safety.py](tests/hermes_cli/test_commands_bundle_catalog_safety.py)
- [ui-tui/src/__tests__/details.test.ts](ui-tui/src/__tests__/details.test.ts)
- [ui-tui/src/domain/details.ts](ui-tui/src/domain/details.ts)
- [website/docs/getting-started/quickstart.md](website/docs/getting-started/quickstart.md)
- [website/docs/integrations/providers.md](website/docs/integrations/providers.md)
- [website/docs/reference/cli-commands.md](website/docs/reference/cli-commands.md)
- [website/docs/reference/environment-variables.md](website/docs/reference/environment-variables.md)
- [website/docs/reference/slash-commands.md](website/docs/reference/slash-commands.md)
- [website/docs/user-guide/cli.md](website/docs/user-guide/cli.md)
- [website/docs/user-guide/configuration.md](website/docs/user-guide/configuration.md)
- [website/docs/user-guide/desktop.md](website/docs/user-guide/desktop.md)
- [website/docs/user-guide/features/fallback-providers.md](website/docs/user-guide/features/fallback-providers.md)
- [website/docs/user-guide/messaging/index.md](website/docs/user-guide/messaging/index.md)
- [website/docs/user-guide/tui.md](website/docs/user-guide/tui.md)
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/reference/environment-variables.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/reference/environment-variables.md)
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/configuration.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/configuration.md)
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/features/fallback-providers.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/features/fallback-providers.md)

</details>



## Purpose and scope

The Messaging Gateway serves as the centralized service entry point for Hermes Agent’s multi-platform messaging integrations. It initializes configured adapters, manages process lifecycles via `GatewayRunner` [gateway/run.py:1-4](), and routes incoming platform conversations to agent sessions and the core agent loop [run_agent.py:1-7](). This parent page introduces the gateway architecture and its core subsystems, while detailed technical implementations are delegated to dedicated child pages. 

Sources: [gateway/run.py:1-4](), [run_agent.py:1-7]()

## Architecture Overview

At a high level, the messaging gateway connects platform-facing APIs and webhooks to `AIAgent` instances [run_agent.py:2-6]() and persistent session storage. Its runtime runner (`GatewayRunner` in [gateway/run.py:3]()) handles service orchestration, multiplexed multi-profile hosting, and cron scheduling integration.

**Diagram: Gateway concepts mapped to code entities**

```mermaid
flowchart LR
    Platforms["Messaging Platforms"] --> Adapters["BasePlatformAdapter subclasses"]
    Adapters --> Runner["GatewayRunner (gateway/run.py)"]
    Runner --> Agent["AIAgent (run_agent.py)"]
    Agent --> State["SQLite State Store (state.db)"]
    CLI["CLI Commands (hermes_cli/main.py)"] --> Runner
```

Sources: [gateway/run.py:1-4](), [run_agent.py:2-6](), [hermes_cli/main.py:1-10]()

The gateway can be executed directly via the command-line interface [hermes_cli/main.py:2-6]() or managed as a background system service. For details on runner orchestration, routing, session expiration, and cron integration, see [Gateway Architecture](#7.1).

Sources: [gateway/run.py:1-4](), [hermes_cli/main.py:2-6]()

## Gateway Architecture

The gateway subcommand provides comprehensive controls to manage the service lifecycle, supporting operations such as `run`, `start`, `stop`, `restart`, and `status`. The runtime runner manages cache bounds (`_AGENT_CACHE_MAX_SIZE`) and housekeeping workers (`_HOUSEKEEPING_MAX_WORKERS`) [gateway/run.py:53-68]().

**Diagram: Gateway lifecycle mapping to code entities**

```mermaid
flowchart TD
    Command["hermes gateway run (hermes_cli/main.py)"] --> Entry["start_gateway (gateway/run.py)"]
    Entry --> ServiceMgmt["Service Management"]
    ServiceMgmt --> Runner["GatewayRunner (gateway/run.py)"]
    Runner --> SessionCache["_AGENT_CACHE_MAX_SIZE (gateway/run.py:53)"]
    Runner --> Housekeeping["_run_housekeeping_in_executor (gateway/run.py:66)"]

    subgraph "Lifecycle & Supervision"
        direction LR
        Startup["Arm Startup Watchdog"]
        Drain["restart_drain_timeout (config_defaults.py:99)"]
    end

    Entry --> Startup
    Runner --> Drain
```

Sources: [gateway/run.py:3-68](), [hermes_cli/main.py:2-70](), [hermes_cli/config_defaults.py:99-105]()

For complete details on `GatewayRunner`, its execution submodules, message routing, session expiry, service management, multiplexed multi-profile hosting, and cron scheduler integration, see [Gateway Architecture](#7.1).

Sources: [gateway/run.py:1-4](), [hermes_cli/main.py:2-7](), [hermes_cli/config_defaults.py:99-105]()

## Platform Adapters

Platform adapters form the boundary between external messaging services and the gateway's internal message routing logic. The `BasePlatformAdapter` interface normalizes inbound events and outbound message delivery across diverse protocols. Supported integrations include Telegram, Discord, Slack, WhatsApp, Matrix, Feishu, Signal, API servers, A2A connectors, and webhooks [gateway/run.py:1-4](), [run_agent.py:107]().

For specifications on the platform adapter interface, stream consumer delivery, and individual platform implementations, see [Platform Adapters](#7.2).

Sources: [gateway/run.py:1-4](), [run_agent.py:107]()

## Session and Media Management

Gateway conversations tie incoming platform threads to persistent session records stored within the SQLite state store. The gateway maintains delivery ledgers, handles media caching and platform-specific message formatting, and processes user interrupts to safely halt active agent turns [run_agent.py:105-119](). Background workers track session liveness and manage activity provenance [run_agent.py:43-88]().

For details on session persistence, media management, delivery ledgers, interrupt handling, streaming consumers, and message formatting, see [Session and Media Management](#7.3).

Sources: [gateway/run.py:1-4](), [run_agent.py:43-119]()

## Security and Pairing

To secure multi-user deployments, the gateway incorporates allowlist filtering, authorization mixins, and a direct-message (DM) pairing system for channel discovery. These access control primitives ensure that unauthorized users or unapproved chats cannot trigger agent executions [gateway/run.py:40-48]().

For details on allowlist configurations, authz mixins, channel directories, the DM pairing workflow, and the gateway security model, see [Security and Pairing](#7.4).

Sources: [gateway/run.py:40-48]()

## Hosted Rooms and Group Chat

Hosted rooms extend the gateway's capabilities into multi-user Bot Mode group chats. This subsystem provides durable room identities backed by append-only event logs, replica coordination, peer HTTP protocols, discussion drivers, and strict execution and policy checkpoints [gateway/run.py:1-30]().

For documentation on durable room identities, append-only event logs, replicas, peer communication, and policy checkpoints, see [Hosted Rooms and Group Chat](#7.5).

Sources: [gateway/run.py:1-30]()

---

