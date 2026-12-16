<!-- source: DeepWiki mcp.deepwiki.com · repo activepieces/activepieces · page 4 Backend Architecture · fetched 2026-11-13 -->

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/workflows/warm-ci-cache.yml](.github/workflows/warm-ci-cache.yml)
- [benchmark/EXPERIMENTS.md](benchmark/EXPERIMENTS.md)
- [benchmark/k8s-sandbox.yaml](benchmark/k8s-sandbox.yaml)
- [brain/knowledge/engineering/ci-pipeline.md](brain/knowledge/engineering/ci-pipeline.md)
- [docs/admin-guide/guides/sso.mdx](docs/admin-guide/guides/sso.mdx)
- [docs/admin-guide/security/audit-logs/overview.mdx](docs/admin-guide/security/audit-logs/overview.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/install/architecture/benchmark.mdx](docs/install/architecture/benchmark.mdx)
- [docs/install/architecture/latency.mdx](docs/install/architecture/latency.mdx)
- [docs/install/configure-operate/production-setup.mdx](docs/install/configure-operate/production-setup.mdx)
- [docs/install/configure-operate/separate-workers.mdx](docs/install/configure-operate/separate-workers.mdx)
- [docs/openapi.json](docs/openapi.json)
- [docs/resources/diagrams/worker-scaling.html](docs/resources/diagrams/worker-scaling.html)
- [docs/resources/diagrams/worker-scaling.png](docs/resources/diagrams/worker-scaling.png)
- [packages/cli/.eslintrc.json](packages/cli/.eslintrc.json)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/lib/commands/benchmark.spec.ts](packages/cli/src/lib/commands/benchmark.spec.ts)
- [packages/cli/src/lib/commands/benchmark.ts](packages/cli/src/lib/commands/benchmark.ts)
- [packages/cli/src/lib/commands/build-piece.ts](packages/cli/src/lib/commands/build-piece.ts)
- [packages/cli/src/lib/commands/create-action.ts](packages/cli/src/lib/commands/create-action.ts)
- [packages/cli/src/lib/commands/create-piece.ts](packages/cli/src/lib/commands/create-piece.ts)
- [packages/cli/src/lib/commands/create-trigger.ts](packages/cli/src/lib/commands/create-trigger.ts)
- [packages/cli/src/lib/commands/generate-translation-file-for-piece.ts](packages/cli/src/lib/commands/generate-translation-file-for-piece.ts)
- [packages/cli/src/lib/commands/publish-piece.ts](packages/cli/src/lib/commands/publish-piece.ts)
- [packages/cli/src/lib/commands/sync-pieces.ts](packages/cli/src/lib/commands/sync-pieces.ts)
- [packages/cli/src/lib/utils/files.ts](packages/cli/src/lib/utils/files.ts)
- [packages/cli/src/lib/utils/piece-utils.ts](packages/cli/src/lib/utils/piece-utils.ts)
- [packages/cli/tsconfig.json](packages/cli/tsconfig.json)
- [packages/cli/tsconfig.spec.json](packages/cli/tsconfig.spec.json)
- [packages/core/shared/package.json](packages/core/shared/package.json)
- [packages/core/shared/src/lib/core/health/index.ts](packages/core/shared/src/lib/core/health/index.ts)
- [packages/core/shared/src/lib/ee/project-members/project-member.ts](packages/core/shared/src/lib/ee/project-members/project-member.ts)
- [packages/server/api/src/app/app.ts](packages/server/api/src/app/app.ts)
- [packages/server/api/src/app/authentication/authentication-utils.ts](packages/server/api/src/app/authentication/authentication-utils.ts)
- [packages/server/api/src/app/authentication/authentication.service.ts](packages/server/api/src/app/authentication/authentication.service.ts)
- [packages/server/api/src/app/authentication/user-identity/user-identity-service.ts](packages/server/api/src/app/authentication/user-identity/user-identity-service.ts)
- [packages/server/api/src/app/database/database-connection.ts](packages/server/api/src/app/database/database-connection.ts)
- [packages/server/api/src/app/database/migration/postgres/1747819919988-RenameProjectBillingToPlatformPLan.ts](packages/server/api/src/app/database/migration/postgres/1747819919988-RenameProjectBillingToPlatformPLan.ts)
- [packages/server/api/src/app/database/migration/postgres/1761570485475-RemoveTasksAndTasksLimit.ts](packages/server/api/src/app/database/migration/postgres/1761570485475-RemoveTasksAndTasksLimit.ts)
- [packages/server/api/src/app/database/migration/postgres/1764866386989-DropProjectIdFromPieceMetadata.ts](packages/server/api/src/app/database/migration/postgres/1764866386989-DropProjectIdFromPieceMetadata.ts)
- [packages/server/api/src/app/database/migration/postgres/1764867709704-UnifyCommunityWithEnterprise.ts](packages/server/api/src/app/database/migration/postgres/1764867709704-UnifyCommunityWithEnterprise.ts)
- [packages/server/api/src/app/database/migration/postgres/1765461560795-AddStepsExecutedAndAICreditsToFlowRun.ts](packages/server/api/src/app/database/migration/postgres/1765461560795-AddStepsExecutedAndAICreditsToFlowRun.ts)
- [packages/server/api/src/app/database/postgres-connection.ts](packages/server/api/src/app/database/postgres-connection.ts)
- [packages/server/api/src/app/database/sqlite-connection.ts](packages/server/api/src/app/database/sqlite-connection.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts)
- [packages/server/api/src/app/ee/projects/platform-project-controller.ts](packages/server/api/src/app/ee/projects/platform-project-controller.ts)
- [packages/server/api/src/app/ee/projects/platform-project-service.ts](packages/server/api/src/app/ee/projects/platform-project-service.ts)
- [packages/server/api/src/app/ee/projects/project-members/project-member.controller.ts](packages/server/api/src/app/ee/projects/project-members/project-member.controller.ts)
- [packages/server/api/src/app/ee/projects/project-members/project-member.service.ts](packages/server/api/src/app/ee/projects/project-members/project-member.service.ts)
- [packages/server/api/src/app/ee/projects/project-plan/project-plan.service.ts](packages/server/api/src/app/ee/projects/project-plan/project-plan.service.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-entity.ts](packages/server/api/src/app/flows/flow-run/flow-run-entity.ts)
- [packages/server/api/src/app/flows/flow-run/flow-runs-queue.ts](packages/server/api/src/app/flows/flow-run/flow-runs-queue.ts)
- [packages/server/api/src/app/health/health.module.ts](packages/server/api/src/app/health/health.module.ts)
- [packages/server/api/src/app/health/health.service.ts](packages/server/api/src/app/health/health.service.ts)
- [packages/server/api/src/app/helper/app-machine-cache.ts](packages/server/api/src/app/helper/app-machine-cache.ts)
- [packages/server/api/src/app/platform/platform.controller.ts](packages/server/api/src/app/platform/platform.controller.ts)
- [packages/server/api/src/app/platform/platform.entity.ts](packages/server/api/src/app/platform/platform.entity.ts)
- [packages/server/api/src/app/platform/platform.service.ts](packages/server/api/src/app/platform/platform.service.ts)
- [packages/server/api/src/app/project/project-entity.ts](packages/server/api/src/app/project/project-entity.ts)
- [packages/server/api/src/app/project/project-service.ts](packages/server/api/src/app/project/project-service.ts)
- [packages/server/api/src/app/server.ts](packages/server/api/src/app/server.ts)
- [packages/server/api/src/app/user-invitations/user-invitation.module.ts](packages/server/api/src/app/user-invitations/user-invitation.module.ts)
- [packages/server/api/src/app/user-invitations/user-invitation.service.ts](packages/server/api/src/app/user-invitations/user-invitation.service.ts)
- [packages/server/api/src/app/user/user-service.ts](packages/server/api/src/app/user/user-service.ts)
- [packages/server/api/test/helpers/mocks/index.ts](packages/server/api/test/helpers/mocks/index.ts)
- [packages/server/api/test/integration/ce/authentication/authentication.test.ts](packages/server/api/test/integration/ce/authentication/authentication.test.ts)
- [packages/server/api/test/integration/ce/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/ce/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/cloud/audit-event/authentication-audit-events.test.ts](packages/server/api/test/integration/cloud/audit-event/authentication-audit-events.test.ts)
- [packages/server/api/test/integration/cloud/authn/cloud-authn.test.ts](packages/server/api/test/integration/cloud/authn/cloud-authn.test.ts)
- [packages/server/api/test/integration/cloud/flow/flow.test.ts](packages/server/api/test/integration/cloud/flow/flow.test.ts)
- [packages/server/api/test/integration/cloud/managed-authn/external-token.test.ts](packages/server/api/test/integration/cloud/managed-authn/external-token.test.ts)
- [packages/server/api/test/integration/cloud/otp/otp.test.ts](packages/server/api/test/integration/cloud/otp/otp.test.ts)
- [packages/server/api/test/integration/cloud/piece-metadata/piece-metadata.test.ts](packages/server/api/test/integration/cloud/piece-metadata/piece-metadata.test.ts)
- [packages/server/api/test/integration/cloud/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/cloud/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/cloud/platform/platform.test.ts](packages/server/api/test/integration/cloud/platform/platform.test.ts)
- [packages/server/api/test/integration/cloud/project-members/project-members.test.ts](packages/server/api/test/integration/cloud/project-members/project-members.test.ts)
- [packages/server/api/test/integration/cloud/project/project.test.ts](packages/server/api/test/integration/cloud/project/project.test.ts)
- [packages/server/api/test/integration/cloud/user-invitations/user-invitations.test.ts](packages/server/api/test/integration/cloud/user-invitations/user-invitations.test.ts)
- [packages/server/api/test/integration/ee/authn/ee-authn.test.ts](packages/server/api/test/integration/ee/authn/ee-authn.test.ts)
- [packages/server/api/test/integration/ee/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/ee/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/ee/sso-domain/sso-domain.test.ts](packages/server/api/test/integration/ee/sso-domain/sso-domain.test.ts)
- [packages/web/src/app/routes/platform/infra/health/components/status-line-chart.tsx](packages/web/src/app/routes/platform/infra/health/components/status-line-chart.tsx)
- [packages/web/src/app/routes/platform/infra/health/components/system-health-tab.tsx](packages/web/src/app/routes/platform/infra/health/components/system-health-tab.tsx)
- [packages/web/src/app/routes/platform/security/sso/domain-verification.tsx](packages/web/src/app/routes/platform/security/sso/domain-verification.tsx)
- [packages/web/src/app/routes/platform/security/sso/domains-section.tsx](packages/web/src/app/routes/platform/security/sso/domains-section.tsx)
- [packages/web/src/app/routes/platform/security/sso/verify-domain-dialog.tsx](packages/web/src/app/routes/platform/security/sso/verify-domain-dialog.tsx)
- [packages/web/test/app/routes/platform/infra/health/components/system-health-tab.test.tsx](packages/web/test/app/routes/platform/infra/health/components/system-health-tab.test.tsx)
- [packages/web/test/app/routes/platform/security/sso/sso-page.test.tsx](packages/web/test/app/routes/platform/security/sso/sso-page.test.tsx)
- [tools/scripts/utils/publish-npm-package.ts](tools/scripts/utils/publish-npm-package.ts)

</details>



This page provides an overview of the Fastify-based API server backend in Activepieces, detailing its middleware stack, module organization, edition-based feature loading, and the core subsystems that power the platform.

The backend is built as a modular Fastify application (`server-api`) designed for scalability, multi-tenancy, and secure execution. It leverages TypeORM for multi-database support, integrates with BullMQ via Redis for asynchronous queuing, and implements a strict middleware stack for authentication, authorization, and role-based access control (RBAC).

---

## System Architecture & Middleware Stack

The API server initialization routine in `packages/server/api/src/app/app.ts` configures global plugins, Fastify hooks, and routes. Incoming HTTP requests pass through a security and validation pipeline before reaching domain modules. Authentication is handled by `authenticationMiddleware` (`packages/server/api/src/app/core/security/v2/authn/authentication-middleware.ts`), followed by authorization checks (`authorizationMiddleware` and `rbacMiddleware`) which enforce project and platform permissions.

Diagram: Middleware and Security Request Pipeline
```mermaid
graph TD
    Request["Incoming HTTP Request"] --> FastifyInstance["Fastify Instance app.ts"]
    FastifyInstance --> Authn["authenticationMiddleware"]
    Authn --> Authz["authorizationMiddleware"]
    Authz --> Rbac["rbacMiddleware"]
    Rbac --> ModuleRouter["Domain Controller / Module Route Handler"]

    subgraph "Code Entities"
        FastifyInstance -->|"initializes"| App["app.ts:1-649"]
        Authn -->|"verifies token"| AuthnMiddleware["authentication-middleware.ts"]
        Rbac -->|"enforces roles"| RbacMiddleware["rbac-middleware.ts"]
    end
```

**Sources:**
*   [packages/server/api/src/app/app.ts:1-648]()
*   [packages/server/api/src/app/core/security/v2/authn/authentication-middleware.ts:1-19]()
*   [packages/server/api/src/app/ee/authentication/project-role/rbac-middleware.ts:1-40]()

---

## Module Organization and Edition-Based Loading

Activepieces supports multiple deployment editions (`ApEdition.COMMUNITY`, `ApEdition.CLOUD`, and `ApEdition.ENTERPRISE`). The server dynamically loads enterprise modules, billing providers, and administrative controllers based on environment flags and the active license key. Core modules (`flowModule`, `projectModule`, `fileModule`) are always loaded, while enterprise extensions are conditionally registered during server startup in `app.ts`.

Diagram: Module Organization and Edition Loading
```mermaid
graph LR
    Startup["server.ts"] --> App["app.ts: setupApp"]
    App --> Edition{"system.getEdition()"}
    
    Edition -->|"COMMUNITY"| CE["Community Modules<br/>flowModule, webhookModule"]
    Edition -->|"CLOUD"| Cloud["Cloud Modules<br/>platformPlanModule, autumnBillingProvider"]
    Edition -->|"ENTERPRISE"| EE["Enterprise Modules<br/>auditEventModule, gitRepoModule, scimModule"]

    subgraph "Code Entities"
        App -->|"calls"| ServerUtils["server-utils"]
        Cloud -->|"imports"| Autumn["autumn-billing.ts:1-120"]
        EE -->|"imports"| GitSync["git-sync.module.ts:1-45"]
    end
```

**Sources:**
*   [packages/server/api/src/app/app.ts:1-85]()
*   [packages/server/api/src/app/server.ts:1-60]()
*   [packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-billing.ts:1-50]()

---

## Subsystem Overviews

The backend functionality is divided into several major subsystems, detailed in their respective child pages:

### 4.1. Database Layer and Migrations
Activepieces uses TypeORM with support for PostgreSQL, SQLite, and PGLite. Entities are centralized in `database-connection.ts`, while migrations are split between common schema updates and engine-specific syntax adjustments. A background migration runner ensures smooth schema evolution.
For details, see [Database Layer and Migrations](#4.1).

**Sources:**
*   [packages/server/api/src/app/database/database-connection.ts:1-218]()
*   [packages/server/api/src/app/database/postgres-connection.ts:1-70]()
*   [packages/server/api/src/app/database/sqlite-connection.ts:1-80]()

### 4.2. Flow Management API
Flows and versions are managed via `flowService` and `flowVersionService`. Modifications follow a strict operation system (`FlowOperationType`), ensuring version locking, atomic updates, and consistent import/export behavior.
For details, see [Flow Management API](#4.2).

**Sources:**
*   [packages/server/api/src/app/flows/flow/flow.entity.ts:1-50]()

### 4.3. Billing and Quota System
Enterprise and Cloud editions manage entitlements and limits via the `PlatformPlan` entity and `billingProvider` abstraction (such as the Autumn billing provider). Credit gating (`CreditCheckSpeed`) and usage metrics enforce project limits.
For details, see [Billing and Quota System](#4.3).

**Sources:**
*   [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts:1-40]()
*   [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts:1-60]()

### 4.4. Webhook Handling
The webhook module ingests incoming requests from external services, handling both synchronous and asynchronous modes, payload offloading, handshake verification, and triggering downstream flow runs through `engineResponseWatcher`.
For details, see [Webhook Handling](#4.4).

**Sources:**
*   [packages/server/api/src/app/app.ts:90-95]()

### 4.5. Platform Administration
Multi-tenancy and platform-level administration are powered by `platformService` and `projectService`, managing user invitations, project creation, SSO/SAML configurations, audit logs, and global connections.
For details, see [Platform Administration](#4.5).

**Sources:**
*   [packages/server/api/src/app/platform/platform.service.ts:1-120]()
*   [packages/server/api/src/app/project/project-service.ts:1-100]()

### 4.6. Tables and Built-in Database
The Tables feature provides relational data storage (`TableEntity`, `FieldEntity`, `RecordEntity`, `CellEntity`) with built-in CRUD operations, CSV imports, and `TableWebhookEntity` triggers that seamlessly invoke automated flows.
For details, see [Tables and Built-in Database](#4.6).

**Sources:**
*   [packages/server/api/src/app/database/database-connection.ts:55-65]()

### 4.7. File Storage and Sample Data
Binary payloads, step logs, and sample data are managed through a storage service abstraction supporting local disks and S3-compatible storage via `s3Helper`, secured by temporary access tokens.
For details, see [File Storage and Sample Data](#4.7).

**Sources:**
*   [packages/server/api/src/app/file/file.entity.ts:1-40]()

### 4.8. System Configuration and Feature Flags
System behavior is governed by `AP_*` environment properties validated through `system-validator`. The `flagService` coordinates runtime flags, enterprise feature hooks, and anti-abuse mechanisms like ZeroBounce during user sign-ups.
For details, see [System Configuration and Feature Flags](#4.8).

**Sources:**
*   [packages/server/api/src/app/authentication/authentication.service.ts:20-35]()
*   [packages/server/api/src/app/flags/flag.service.ts:1-40]()

---

