<!-- source: DeepWiki mcp.deepwiki.com · repo Tracer-Cloud/opensre · page 8 Gateway & Hosted Service · fetched 2026-11-19 -->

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

