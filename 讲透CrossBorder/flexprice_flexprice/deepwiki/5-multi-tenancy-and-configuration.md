<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · page 5 Multi-Tenancy and Configuration · fetched 2026-11-17 -->

# Multi-Tenancy and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/prds/adding-new-settings.md](docs/prds/adding-new-settings.md)
- [docs/prds/settings_type_safety_generics.md](docs/prds/settings_type_safety_generics.md)
- [internal/api/dto/environment.go](internal/api/dto/environment.go)
- [internal/api/dto/settings.go](internal/api/dto/settings.go)
- [internal/api/dto/tenant.go](internal/api/dto/tenant.go)
- [internal/api/v1/environment.go](internal/api/v1/environment.go)
- [internal/api/v1/feature.go](internal/api/v1/feature.go)
- [internal/api/v1/settings.go](internal/api/v1/settings.go)
- [internal/api/v1/tenant.go](internal/api/v1/tenant.go)
- [internal/domain/environment/model.go](internal/domain/environment/model.go)
- [internal/domain/environment/repository.go](internal/domain/environment/repository.go)
- [internal/domain/settings/model.go](internal/domain/settings/model.go)
- [internal/domain/settings/repository.go](internal/domain/settings/repository.go)
- [internal/repository/ent/auth.go](internal/repository/ent/auth.go)
- [internal/repository/ent/environment.go](internal/repository/ent/environment.go)
- [internal/repository/ent/settings.go](internal/repository/ent/settings.go)
- [internal/temporal/activities/environment/environment_activities.go](internal/temporal/activities/environment/environment_activities.go)
- [internal/temporal/models/environment_clone.go](internal/temporal/models/environment_clone.go)
- [internal/temporal/workflows/environment_clone_workflow.go](internal/temporal/workflows/environment_clone_workflow.go)
- [internal/testutil/inmemory_environment_store.go](internal/testutil/inmemory_environment_store.go)
- [internal/testutil/inmemory_settings_store.go](internal/testutil/inmemory_settings_store.go)
- [internal/types/environment.go](internal/types/environment.go)
- [internal/types/settings.go](internal/types/settings.go)

</details>



FlexPrice provides robust multi-tenancy and configuration capabilities designed for secure SaaS deployments. Every operation is scoped to a specific tenant and environment, ensuring strict data isolation across organizational boundaries and isolated workspaces.

This page serves as an architectural overview of the multi-tenant and configuration domains. Detailed child pages cover specific implementation mechanics:
- [Tenant and Environment Model](#5.1) — Explain the two-level isolation model (`tenant_id` and `environment_id`), multiple environments per tenant, environment cloning, and creation limits.
- [Multi-Tenant Data Isolation](#5.2) — Detail the data isolation strategy including context propagation, query filtering, composite indexes, mixins, and cache key generation for tenant isolation.
- [Configuration Management and Settings](#5.3) — Explain the `SettingsService`, type-safe generic methods, tenant-level vs environment-level settings, default value merging, validation patterns, and the `bonus_credits_topup_config` setting.
- [Customer Management and Onboarding](#5.4) — Document customer creation, `external_customer_id` mapping, automatic onboarding via Temporal workflows when events arrive for unknown customers, and customer status management.
- [Customer Portal](#5.5) — Explain the self-service customer portal: `CustomerPortalService`, `CreatePortalSession`, portal-scoped JWT authentication, and available read/write operations.

---

## 5.1. Tenant and Environment Model

FlexPrice employs a two-level organizational structure where a top-level `Tenant` represents an independent organization, and `Environment` partitions inside that tenant (such as production and development workspaces) [internal/domain/environment/model.go:8-14](). Tenants are created with specific billing details and status metadata [internal/api/dto/tenant.go:50-97](). Environments support automated cloning via Temporal workflows (`EnvironmentCloneWorkflow`) to copy published features and plans from a source environment to a target environment [internal/temporal/workflows/environment_clone_workflow.go:18-23](), [internal/temporal/models/environment_clone.go:9-19](). The `TenantConfig` setting defines limits on the number of production and development environments a tenant can create, as well as the maximum number of users [internal/types/settings.go:110-114]().

**Diagram: Tenant and Environment Model Mapping**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Org["Tenant Organization"]
        Workspace["Environment Workspace"]
        Cloner["Environment Cloning"]
        Limits["Environment Creation Limits"]
    end

    subgraph "CodeEntitySpace"
        TenantStruct["tenant.Tenant"]
        EnvStruct["environment.Environment"]
        CloneReq["dto.CloneEnvironmentRequest"]
        Workflow["EnvironmentCloneWorkflow"]
        TenantConfigStruct["types.TenantConfig"]
        
        Org --> TenantStruct
        Workspace --> EnvStruct
        Cloner --> CloneReq
        CloneReq --> Workflow
        Limits --> TenantConfigStruct
    end
```

For details, see [Tenant and Environment Model](#5.1).

Sources: [internal/domain/environment/model.go:8-14](), [internal/api/dto/environment.go:41-49](), [internal/api/dto/tenant.go:50-97](), [internal/temporal/workflows/environment_clone_workflow.go:18-23](), [internal/temporal/models/environment_clone.go:9-19](), [internal/types/settings.go:110-114]()

---

## 5.2. Multi-Tenant Data Isolation

Data isolation is enforced at every layer of the application stack. Context propagation utilities (`types.GetTenantID` and `types.GetEnvironmentID`) inject organizational identifiers into execution contexts, which are automatically appended to database repository query filters, composite indexes, and Redis cache keys. This defense-in-depth approach prevents cross-tenant or cross-environment data exposure. For example, the `GetTenantByID` API handler explicitly checks if the requested tenant ID matches the one in the context to prevent unauthorized access [internal/api/v1/tenant.go:41-58](). Similarly, environment repository operations like `Get` and `List` filter by `TenantID` [internal/repository/ent/environment.go:98](), [internal/repository/ent/environment.go:148]().

For details, see [Multi-Tenant Data Isolation](#5.2).

Sources: [internal/api/v1/tenant.go:41-58](), [internal/repository/ent/environment.go:98](), [internal/repository/ent/environment.go:148]()

---

## 5.3. Configuration Management and Settings

Configuration is managed centrally via the `SettingsService` and `settingsRepository` abstractions. Settings can operate at either the tenant level (global across environments, e.g., `SettingKeyTenantConfig`) or the environment level (scoped to a specific workspace). The system features type-safe generic methods for retrieval and updates, default value merging, validation patterns, and specialized configurations like `SettingKeyBonusCreditsTopupConfig` for slab-based credit rewards [internal/types/settings.go:22-40](). The `CreateSettingRequest` DTO handles the distinction, setting `EnvironmentID` to `NULL` for tenant-level settings [internal/api/dto/settings.go:46-50](). The `settingsRepository` provides methods like `GetByKey` and `GetTenantLevelSettingByKey` to retrieve settings based on their scope [internal/domain/settings/repository.go:18-19]().

**Diagram: Configuration Service Mapping**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ConfigMgmt["Configuration Management"]
        TypeSafeAccess["Type-Safe Settings"]
        TenantLevel["Tenant-Level Settings"]
        EnvironmentLevel["Environment-Level Settings"]
    end

    subgraph "CodeEntitySpace"
        Service["SettingsService"]
        Repo["settingsRepository"]
        DTO["dto.CreateSettingRequest"]
        SettingKeyEnum["types.SettingKey"]
        TenantConfigKey["types.SettingKeyTenantConfig"]
        
        ConfigMgmt --> Service
        Service --> Repo
        TypeSafeAccess --> DTO
        TenantLevel --> TenantConfigKey
        EnvironmentLevel --> SettingKeyEnum
        Repo -- "GetTenantLevelSettingByKey()" --> TenantLevel
        Repo -- "GetByKey()" --> EnvironmentLevel
    end
```

For details, see [Configuration Management and Settings](#5.3).

Sources: [internal/api/dto/settings.go:38-54](), [internal/repository/ent/settings.go:43-54](), [internal/types/settings.go:22-40](), [internal/api/dto/settings.go:46-50](), [internal/domain/settings/repository.go:18-19]()

---

## 5.4. Customer Management and Onboarding

Customers form the primary domain subject for billing, subscriptions, and invoicing. Customers are isolated by tenant and environment, and can be mapped using external identifiers via `external_customer_id`. When usage events arrive for unknown external customers, FlexPrice triggers an automatic onboarding pipeline using Temporal workflows, ensuring continuous event processing without manual intervention. The `SettingKeyCustomerOnboarding` configuration allows tenants to customize this onboarding behavior [internal/types/settings.go:25]().

For details, see [Customer Management and Onboarding](#5.4).

Sources: [internal/api/dto/tenant.go:130-133](), [internal/types/settings.go:25]()

---

## 5.5. Customer Portal

The customer portal provides end-users with a self-service interface to inspect their billing state. Managed through `CustomerPortalService`, the portal handles session initialization (`CreatePortalSession`), issues portal-scoped JWT authentication tokens, and exposes read/write operations for subscriptions, invoices, wallet balances, and usage summaries. The `SettingKeyCustomerPortalConfig` allows tenants to configure aspects of their customer portal [internal/types/settings.go:32](). The `GetTenantBillingUsage` API endpoint provides a summary of a tenant's billing usage, which can be exposed through the portal [internal/api/v1/tenant.go:105-113]().

For details, see [Customer Portal](#5.5).

Sources: [internal/api/v1/tenant.go:105-113](), [internal/types/settings.go:32]()

---

