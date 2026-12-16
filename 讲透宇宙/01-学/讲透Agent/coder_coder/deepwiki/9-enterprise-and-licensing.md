<!-- source: DeepWiki mcp.deepwiki.com · repo coder/coder · page 9 Enterprise and Licensing · fetched 2026-11-13 -->

# Enterprise and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/database/queries/aibridge.sql](coderd/database/queries/aibridge.sql)
- [codersdk/aibridge.go](codersdk/aibridge.go)
- [codersdk/licenses.go](codersdk/licenses.go)
- [enterprise/coderd/aibridge.go](enterprise/coderd/aibridge.go)
- [enterprise/coderd/aibridge_test.go](enterprise/coderd/aibridge_test.go)
- [enterprise/coderd/coderd.go](enterprise/coderd/coderd.go)
- [enterprise/coderd/coderd_test.go](enterprise/coderd/coderd_test.go)
- [enterprise/coderd/coderdenttest/coderdenttest.go](enterprise/coderd/coderdenttest/coderdenttest.go)
- [enterprise/coderd/license/license.go](enterprise/coderd/license/license.go)
- [enterprise/coderd/license/license_test.go](enterprise/coderd/license/license_test.go)
- [enterprise/coderd/licenses.go](enterprise/coderd/licenses.go)
- [enterprise/coderd/licenses_test.go](enterprise/coderd/licenses_test.go)
- [site/src/modules/dashboard/LicenseBanner/LicenseBanner.tsx](site/src/modules/dashboard/LicenseBanner/LicenseBanner.tsx)
- [site/src/modules/dashboard/LicenseBanner/LicenseBannerView.stories.tsx](site/src/modules/dashboard/LicenseBanner/LicenseBannerView.stories.tsx)
- [site/src/modules/dashboard/LicenseBanner/LicenseBannerView.tsx](site/src/modules/dashboard/LicenseBanner/LicenseBannerView.tsx)

</details>



## Purpose and Scope

The Enterprise and Licensing section presents an overview of the enterprise layer built around the AGPL-licensed core control plane (`coderd`). This layer wraps open-source components with enterprise-grade licensing controls, digital JWT verification, entitlement enforcement, database encryption, identity synchronization, audit logging, replica coordination, and AI governance capabilities [enterprise/coderd/coderd.go:72-108]().

As a parent page, this document provides a high-level conceptual overview. Detailed technical specifications are covered in the child pages:
- [Licensing and Entitlements](#9.1) — License JWTs, entitlement computation, feature sets and add-ons, trials, license API handlers, and UI banner warnings.
- [Enterprise Subsystems](#9.2) — Audit backends, `dbcrypt` database encryption, IdP sync and SCIM, workspace proxies, replica sync, and usage reporting.

Sources: [enterprise/coderd/coderd.go:72-192]()

---

## High-Level Architecture

The enterprise architecture initializes as a composite layer inside `enterprise/coderd.New`, injecting encryption, custom authorization, licensing checks, and subsystem managers into the base API [enterprise/coderd/coderd.go:72-192]().

```mermaid
graph TD
  subgraph NaturalLanguageSpace["Natural Language Space"]
    Core["AGPL Core Server"] --> EnterpriseWrapper["Enterprise Wrapper API"]
    EnterpriseWrapper --> Lic["Licensing and Entitlements"]
    EnterpriseWrapper --> Subs["Enterprise Subsystems"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    C["coderd.New()"] --> EC["enterprise/coderd.New()"]
    EC --> LM["license.NewManager()"]
    EC --> EM["entitlements.New()"]
    EC --> DC["dbcrypt.New()"]
    EC --> RM["replicasync.Manager"]
  end
```
Sources: [enterprise/coderd/coderd.go:72-192]()

---

## Licensing and Entitlements Overview

Licenses in Coder Enterprise are cryptographically signed JSON Web Tokens (JWT) verified via public keys [enterprise/coderd/license/license.go:1-50](). They declare authorized feature sets, usage limits (such as user count caps), addon modules, and expiration or grace periods. 

The server periodically evaluates active licenses against runtime telemetry and deployment states to compute dynamic entitlements [enterprise/coderd/coderd_test.go:67-124](). For details on the verification logic, claim structures, and API endpoints, see [Licensing and Entitlements](#9.1).

Sources: [enterprise/coderd/coderd.go:99-108](), [enterprise/coderd/coderd_test.go:67-124]()

---

## Enterprise Subsystems Overview

The enterprise layer initializes several subsystems that handle high-availability coordination, data protection, and identity provisioning [enterprise/coderd/coderd.go:131-157]().

```mermaid
graph TD
  subgraph NaturalLanguageSpace["Natural Language Space"]
    SubsystemManager["Subsystem Manager"] --> Audit["Audit Logging"]
    SubsystemManager --> DatabaseEncryption["Database Encryption"]
    SubsystemManager --> Provisioner["Provisioner Daemons"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    SubAPI["enterprise/coderd.New()"] --> AuditCode["agplaudit.NewDBBatcher()"]
    SubAPI --> DbcryptCode["dbcrypt.New()"]
    SubAPI --> ReplicaCode["replicasync.CreateDERPMeshTLSConfig()"]
    SubAPI --> UsageCode["usage.NewDBInserter()"]
  end
```
For deep dives into these subsystems, see [Enterprise Subsystems](#9.2).

Sources: [enterprise/coderd/coderd.go:131-157]()

---

## AI Governance and AI Bridge

The enterprise layer embeds an AI Gateway (`aibridge`) that governs, monitors, and rate-limits model requests across supported providers [enterprise/coderd/aibridge.go:69-124](). 

- Routes are exposed under `/api/v2/ai-gateway` and legacy `/api/v2/aibridge` [enterprise/coderd/aibridge.go:74-86]().
- Data-plane middleware enforces rate limiting, concurrency limits, and Bring-Your-Own-Key (BYOK) restrictions [enterprise/coderd/aibridge.go:129-151]().
- Spend limits and usage metrics are computed per user and group [codersdk/aibridge.go:19-60]().

```mermaid
graph TD
    subgraph "AI Gateway (aibridge)"
        AIGateway["AI Gateway HTTP Handler"]
        AIGateway -- "Routes to" --> UpstreamAIProvider["Upstream AI Provider"]
        AIGateway -- "Enforces" --> RateLimitMW["Rate Limit Middleware"]
        AIGateway -- "Enforces" --> ConcurrencyLimitMW["Concurrency Limit Middleware"]
        AIGateway -- "Enforces" --> BYOKGuardMW["BYOK Guard Middleware"]
        AIGateway -- "Records" --> AISpendMetrics["AI Spend Metrics"]
        AISpendMetrics -- "Per User/Group" --> UserAISpendStatus["UserAISpendStatus"]
        AISpendMetrics -- "Per User/Group" --> OrganizationGroupsAISpend["OrganizationGroupsAISpend"]
    end

    subgraph "Code Entities"
        AIGatewayRoutes["aiGatewayHTTPHandler()"]
        AIGatewayDataPlaneMW["AIGatewayDataPlaneMiddleware()"]
        AIGatewayBYOKGuard["aiGatewayBYOKGuard()"]
        AIBridgeInterceptions["aibridge_interceptions (DB Table)"]
        AIBridgeTokenUsages["aibridge_token_usages (DB Table)"]
        AIBridgeUserPrompts["aibridge_user_prompts (DB Table)"]
        AIBridgeToolUsages["aibridge_tool_usages (DB Table)"]
    end

    AIGatewayRoutes -- "Uses" --> AIGatewayDataPlaneMW
    AIGatewayDataPlaneMW -- "Uses" --> AIGatewayBYOKGuard
    AIGateway -- "Persists data to" --> AIBridgeInterceptions
    AIBridgeInterceptions -- "Related to" --> AIBridgeTokenUsages
    AIBridgeInterceptions -- "Related to" --> AIBridgeUserPrompts
    AIBridgeInterceptions -- "Related to" --> AIBridgeToolUsages
```

Sources: [enterprise/coderd/aibridge.go:69-151](), [codersdk/aibridge.go:19-60](), [coderd/database/queries/aibridge.sql:1-7]()

---

# Links to Child Pages

### 9.1 Licensing and Entitlements
License JWT structure, cryptographic verification, entitlement computations, feature sets and add-ons, trial issuance, API handlers, and UI banner warnings.  
*Details:* [enterprise/coderd/license/license.go:1-50](), [enterprise/coderd/coderd_test.go:67-124]()

### 9.2 Enterprise Subsystems
Audit backend setup, transparent database encryption via `dbcrypt`, SCIM-based identity provider synchronization, workspace proxy health checks, replica state synchronization, and usage reporting.  
*Details:* [enterprise/coderd/coderd.go:131-157](), [enterprise/coderd/aibridge.go:69-151]()

---

