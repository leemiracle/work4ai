<!-- source: DeepWiki mcp.deepwiki.com · repo ArcReel/ArcReel · page 6 Providers, Endpoints, and Configuration · fetched 2026-11-12 -->

# Providers, Endpoints, and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/i18n/vi/errors.ts
- lib/config/registry.py
- lib/config/service.py
- lib/i18n/__init__.py
- lib/i18n/vi/__init__.py
- server/routers/providers.py
- tests/unit/server/routers/test_providers_api.py
- tests/unit/server/routers/test_system_version_api.py

</details>



The **Providers, Endpoints, and Configuration** system provides a centralized framework for managing AI model vendors, custom integrations, declarative endpoints, ComfyUI workflows, and global platform settings. It handles static capability registries, layered model resolution, credential persistence, and runtime dispatch.

## System Architecture Overview

The following diagram illustrates how static configuration registries, database-backed services, and runtime resolvers interact across the system domain layers.

**Providers and Configuration Resolution Flow**
```mermaid
graph TD
    subgraph "Storage_Layer"
        DB_Settings["SystemSettingRepository (lib/config/repository.py)"]
        DB_Providers["ProviderConfigRepository (lib/config/repository.py)"]
        DB_Creds["CredentialRepository (lib/db/repositories/credential_repository.py)"]
    end

    subgraph "Service_Layer"
        SVC["ConfigService (lib/config/service.py)"]
        REG["PROVIDER_REGISTRY (lib/config/registry.py)"]
        RESOLVER["ConfigResolver (lib/config/resolver.py)"]
    end

    subgraph "Delivery_Routers"
        ROUTER_PROV["server/routers/providers.py"]
        ROUTER_SYS["server/routers/system_config.py"]
        ROUTER_CUSTOM["server/routers/custom_providers.py"]
    end

    DB_Settings --> SVC
    DB_Providers --> SVC
    DB_Creds --> SVC
    REG --> SVC
    SVC --> RESOLVER
    ROUTER_PROV --> SVC
    ROUTER_SYS --> SVC
    ROUTER_CUSTOM --> SVC
```
Sources: [lib/config/service.py:117-153](), [lib/config/registry.py:38-91](), [server/routers/providers.py:25-35]()

---

## 6.1 Provider Registry and Config Resolution

The **Provider Registry** serves as the static source of truth for all built-in model vendors, defining model metadata, capabilities, default concurrency lanes, and pricing structures through `ProviderMeta` and `ModelInfo` [lib/config/registry.py:38-90](). The `ConfigService` integrates these static definitions with active database credentials [lib/config/service.py:117-168](), while `ConfigResolver` handles layered model and capability resolution at runtime.

For details, see [Provider Registry and Config Resolution](#6.1).

Sources: [lib/config/registry.py:38-90](), [lib/config/service.py:117-168](), [server/routers/providers.py:53-118]()

---

## 6.2 Custom Providers

The **Custom Providers** subsystem enables integration with any OpenAI-compatible or Google-compatible API backend. It provides automated model discovery (`discover_models`), custom endpoint mapping, capability parsing, and secure credential storage via dedicated database repositories.

For details, see [Custom Providers](#6.2).

Sources: [server/routers/providers.py:53-118](), [lib/config/registry.py:38-90]()

---

## 6.3 Declarative Endpoint Definitions

ArcReel supports **Declarative Endpoint Definitions** to let administrators and advanced users define custom API integration schemas without writing Python code. This layer includes JSON schema validation, response extractors using a subset of JSONPath, trial-run testing tools, and import/export utilities.

For details, see [Declarative Endpoint Definitions](#6.3).

Sources: [lib/config/service.py:117-153]()

---

## 6.4 ComfyUI Workflow Integration

The **ComfyUI Workflow Integration** extends custom backends to support localized or cloud-hosted ComfyUI node graphs. It parses workflow JSON structures, infers node bindings, builds execution requests dynamically, and retrieves rendered media artifacts through specialized runtime adapters.

For details, see [ComfyUI Workflow Integration](#6.4).

Sources: [lib/config/registry.py:38-90]()

---

## 6.5 Endpoint Market

The **Endpoint Market** acts as an extensible marketplace and distribution channel for community-created provider integrations, declarative endpoints, and workflow templates. It manages remote registry sources, local package installation, update tracking, and automated validation in CI publishing workflows.

For details, see [Endpoint Market](#6.5).

Sources: [lib/config/service.py:117-168]()

---

## 6.6 System Configuration UI

The **System Configuration UI** is a comprehensive settings interface divided into dedicated management tabs (agent parameters, provider credentials, media defaults, usage metrics, API keys, endpoints, market integrations, and system version info). It is powered by the `system_config` router and monitors configuration health using the `ConfigStatusStore`.

For details, see [System Configuration UI](#6.6).

Sources: [server/routers/providers.py:53-118](), [lib/config/service.py:117-153]()

---

