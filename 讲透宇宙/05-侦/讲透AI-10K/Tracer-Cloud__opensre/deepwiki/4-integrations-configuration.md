<!-- source: DeepWiki mcp.deepwiki.com · repo Tracer-Cloud/opensre · page 4 Integrations & Configuration · fetched 2026-11-19 -->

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

