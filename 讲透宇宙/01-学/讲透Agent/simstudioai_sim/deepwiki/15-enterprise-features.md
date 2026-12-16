<!-- source: DeepWiki mcp.deepwiki.com · repo simstudioai/sim · page 15 Enterprise Features · fetched 2026-11-13 -->

# Enterprise Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-workspace/action.yml](.github/actions/setup-workspace/action.yml)
- [apps/docs/content/docs/platform/enterprise/scim/entra.mdx](apps/docs/content/docs/platform/enterprise/scim/entra.mdx)
- [apps/docs/content/docs/platform/enterprise/scim/index.mdx](apps/docs/content/docs/platform/enterprise/scim/index.mdx)
- [apps/docs/content/docs/platform/enterprise/scim/meta.json](apps/docs/content/docs/platform/enterprise/scim/meta.json)
- [apps/docs/content/docs/platform/enterprise/scim/okta.mdx](apps/docs/content/docs/platform/enterprise/scim/okta.mdx)
- [apps/docs/content/docs/platform/enterprise/sso.mdx](apps/docs/content/docs/platform/enterprise/sso.mdx)
- [apps/docs/public/static/enterprise/entra/connection.png](apps/docs/public/static/enterprise/entra/connection.png)
- [apps/docs/public/static/enterprise/entra/provision-user.png](apps/docs/public/static/enterprise/entra/provision-user.png)
- [apps/docs/public/static/enterprise/entra/scope.png](apps/docs/public/static/enterprise/entra/scope.png)
- [apps/docs/public/static/enterprise/okta/api-integration.png](apps/docs/public/static/enterprise/okta/api-integration.png)
- [apps/docs/public/static/enterprise/okta/group-push.png](apps/docs/public/static/enterprise/okta/group-push.png)
- [apps/docs/public/static/enterprise/okta/provisioning-actions.png](apps/docs/public/static/enterprise/okta/provisioning-actions.png)
- [apps/sim/app/(auth)/sso/launch/[providerId]/route.test.ts](apps/sim/app/(auth)/sso/launch/[providerId]/route.test.ts)
- [apps/sim/app/(auth)/sso/launch/[providerId]/route.ts](apps/sim/app/(auth)/sso/launch/[providerId]/route.ts)
- [apps/sim/app/api/auth/sso/providers/[providerId]/route.test.ts](apps/sim/app/api/auth/sso/providers/[providerId]/route.test.ts)
- [apps/sim/app/api/auth/sso/providers/route.test.ts](apps/sim/app/api/auth/sso/providers/route.test.ts)
- [apps/sim/app/api/auth/sso/providers/route.ts](apps/sim/app/api/auth/sso/providers/route.ts)
- [apps/sim/app/api/auth/sso/register/route.test.ts](apps/sim/app/api/auth/sso/register/route.test.ts)
- [apps/sim/app/api/auth/sso/register/route.ts](apps/sim/app/api/auth/sso/register/route.ts)
- [apps/sim/app/api/auth/sso/resolve/route.test.ts](apps/sim/app/api/auth/sso/resolve/route.test.ts)
- [apps/sim/app/api/auth/sso/resolve/route.ts](apps/sim/app/api/auth/sso/resolve/route.ts)
- [apps/sim/app/api/organizations/[id]/permission-groups/[groupId]/members/bulk/route.ts](apps/sim/app/api/organizations/[id]/permission-groups/[groupId]/members/bulk/route.ts)
- [apps/sim/app/api/organizations/[id]/permission-groups/[groupId]/members/route.ts](apps/sim/app/api/organizations/[id]/permission-groups/[groupId]/members/route.ts)
- [apps/sim/app/api/organizations/[id]/permission-groups/[groupId]/route.ts](apps/sim/app/api/organizations/[id]/permission-groups/[groupId]/route.ts)
- [apps/sim/app/api/organizations/[id]/permission-groups/route.ts](apps/sim/app/api/organizations/[id]/permission-groups/route.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/hooks/use-workflow-execution.test.tsx](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/hooks/use-workflow-execution.test.tsx)
- [apps/sim/ee/access-control/components/access-control.tsx](apps/sim/ee/access-control/components/access-control.tsx)
- [apps/sim/ee/access-control/utils/permission-check.test.ts](apps/sim/ee/access-control/utils/permission-check.test.ts)
- [apps/sim/ee/access-control/utils/permission-check.ts](apps/sim/ee/access-control/utils/permission-check.ts)
- [apps/sim/ee/scim/TESTING.md](apps/sim/ee/scim/TESTING.md)
- [apps/sim/ee/scim/lib/application/users/deprovision-user.ts](apps/sim/ee/scim/lib/application/users/deprovision-user.ts)
- [apps/sim/ee/sso/components/sso-form.test.tsx](apps/sim/ee/sso/components/sso-form.test.tsx)
- [apps/sim/ee/sso/components/sso-provider-list.tsx](apps/sim/ee/sso/components/sso-provider-list.tsx)
- [apps/sim/ee/sso/components/sso-provider-settings.tsx](apps/sim/ee/sso/components/sso-provider-settings.tsx)
- [apps/sim/ee/sso/components/sso-settings.test.tsx](apps/sim/ee/sso/components/sso-settings.test.tsx)
- [apps/sim/ee/sso/components/sso-settings.tsx](apps/sim/ee/sso/components/sso-settings.tsx)
- [apps/sim/ee/sso/hooks/sso.ts](apps/sim/ee/sso/hooks/sso.ts)
- [apps/sim/hooks/use-permission-config.ts](apps/sim/hooks/use-permission-config.ts)
- [apps/sim/lib/api/contracts/auth.ts](apps/sim/lib/api/contracts/auth.ts)
- [apps/sim/lib/api/contracts/permission-groups.test.ts](apps/sim/lib/api/contracts/permission-groups.test.ts)
- [apps/sim/lib/api/contracts/permission-groups.ts](apps/sim/lib/api/contracts/permission-groups.ts)
- [apps/sim/lib/auth/sso/idp-initiated-login.test.ts](apps/sim/lib/auth/sso/idp-initiated-login.test.ts)
- [apps/sim/lib/auth/sso/idp-initiated-login.ts](apps/sim/lib/auth/sso/idp-initiated-login.ts)

</details>





The Enterprise tier of Sim Studio enhances the platform with advanced capabilities designed for large organizations that require stringent security, comprehensive governance, and scalable management. These enterprise-only features are gated through environment variables, organization subscription plans, and feature flags located in the configuration layer [apps/sim/lib/core/config/env-flags.ts:8-37]().

This page provides a high-level overview of enterprise capabilities, emphasizing how identity management, access control, billing, governance, SCIM provisioning, access requests, and data policies integrate into the Sim Studio architecture. Each sub-topic links to detailed child pages covering implementation and usage.

---

## High-Level Capabilities

Sim Studio’s enterprise features center around the following pillars:

- **Identity & Access:** Single Sign-On (SSO) integration supporting OIDC and SAML 2.0, including domain ownership verification to secure identity federation [apps/sim/ee/sso/components/sso-settings.tsx:1-164]().
- **Access Control & Permission Groups:** Fine-grained permission group configuration to control access to AI models, blocks, and platform features within an organization [apps/sim/ee/access-control/components/access-control.tsx:1-120]().
- **Billing & Subscription Management:** Stripe-backed subscription plans and seat management with organization-wide usage limits and overage handling.
- **Governance & Audit Logs:** Comprehensive audit logs tracking security and billing events, surfaced through an admin dashboard and APIs.
- **Data Drains (Continuous Export):** Enables high-volume, real-time export of logs and telemetry data to external destinations in NDJSON format.
- **Data Retention & Cleanup:** Configurable retention policies for logs, soft-delete resources, and scheduled tasks, including PII redaction integration.
- **Session Policy & Workspace Governance:** Enterprise session lifetime and idle timeout policies, plus workspace forking with lineage and resource promotion.
- **SCIM Provisioning & Directory Sync:** SCIM 2.0 protocol routes for automated user and group synchronization with identity providers.
- **Access Requests & Approval Workflows:** Structured request catalogs, authorization policies, impact previews, and review flows for internal resources.

### Enterprise Logic Flow

The diagram below shows an abstract flow of how enterprise features integrate with user sessions, organization plans, and system gating. It connects top-level entities with feature gates (`isEnterprise`), and enterprise-specific data stores such as SSO providers and user statistics.

```mermaid
graph TD
    subgraph "Request_Context"
        getSession["getSession()"]
        userTable["user_table"]
        organizationTable["organization_table"]
    end

    subgraph "Feature_Gating"
        isEnterprise["isEnterprise(plan)"]
        isSsoEnabled["isSsoEnabled()"]
        isBillingEnabled["isBillingEnabled()"]
        isAccessControlEnabled["isAccessControlEnabled()"]
    end

    subgraph "Enterprise_Entities"
        ssoProviderTable["ssoProvider_table"]
        userStatsTable["userStats_table"]
        retentionOverrideTable["retentionOverride_table"]
        auditLogCapture["audit_log_capture"]
    end

    getSession --> userTable
    userTable --> organizationTable
    organizationTable --> isEnterprise
    
    isEnterprise -- "true" --> ssoProviderTable
    isAccessControlEnabled -- "true" --> organizationTable
    isSsoEnabled -- "true" --> ssoProviderTable
    isBillingEnabled -- "true" --> userStatsTable
    isEnterprise -- "true" --> retentionOverrideTable
```

Sources:  
[apps/sim/lib/billing/plan-helpers.ts:18-32](), [apps/sim/lib/core/config/env-flags.ts:8-37]()

---

## Single Sign-On (SSO) {#15.1}

Sim Studio supports enterprise Single Sign-On integration through both OpenID Connect (OIDC) and SAML 2.0 protocols. This enables organizations to use identity providers such as Okta or Microsoft Entra ID for centralized authentication and user management.

SSO integration includes:

- Domain ownership verification using DNS TXT records, stored in the `ssoDomain` database table to prevent unauthorized SSO configuration.
- API routes for SSO provider registration and management, with explicit verification of administrator roles within the organization [apps/sim/app/api/auth/sso/register/route.ts:1-184]().
- Feature gating using `isSsoEnabled()` combined with enterprise subscription checks to ensure only eligible organizations can configure SSO [apps/sim/ee/sso/components/sso-settings.tsx:1-164]().
- Registration helper scripts for bulk provider setup and migration available in `packages/db/scripts/register-sso-provider.ts` for operators managing initial setup.
- Management UI components for listing, creating, updating, and deleting SSO providers, alongside verified domain and provisioning sections within the settings UI [apps/sim/ee/sso/components/sso-settings.tsx:1-164]().
- Security measures including client secret redaction and domain verification checks to prevent misconfigurations.

For technical details, API routing, and UI considerations, see the dedicated [Single Sign-On (SSO)](#15.1) child page.

Sources:  
[apps/sim/ee/sso/components/sso-settings.tsx:1-164](), [apps/sim/app/api/auth/sso/register/route.ts:1-184](), [packages/db/scripts/register-sso-provider.ts:1-218](), [apps/sim/lib/core/config/env-flags.ts:8-37]()

---

## Access Control & Permission Groups {#15.2}

Enterprise customers can define permission groups regulating access to platform features including AI models, workflow blocks, and integrations. This extends the base role-based access control with fine-grained properties:

- Permission groups target specific workspaces or span the entire organization, enabling scoped governance.
- Permission group configurations map to granular capabilities, such as disabling custom tools, blocking model providers, restricting invitations, or control over public API usage.
- Client-side components like `AccessControl` leverage React hooks (`useUserPermissionConfig`, `usePermissionGroups`) for managing group state and permissions [apps/sim/ee/access-control/components/access-control.tsx:1-120]().
- Server APIs provide REST endpoints for CRUD operations on permission groups and their memberships, validating workspace scopes and organization defaults [apps/sim/lib/api/contracts/permission-groups.ts:1-180]().
- Permission checks include integration blocking, tool usage gating, model usage constraints, and enforcement of organizational policies.
- Feature gating uses `isAccessControlEnabled()` and combines subscription plans with explicit user entitlement flags, ensuring enforcement only on eligible organizations.
- Utility functions and error classes enforce blocking logic and gating rules throughout the platform [apps/sim/ee/access-control/utils/permission-check.ts:1-187]().
- The system gracefully falls back to default organization groups if no workspace-specific group applies, ensuring consistent governance enforcement.

For a detailed explanation of components, APIs, and permission enforcement utility functions, see [Access Control & Permission Groups](#15.2).

Sources:  
[apps/sim/ee/access-control/components/access-control.tsx:1-120](), [apps/sim/lib/api/contracts/permission-groups.ts:1-180](), [apps/sim/ee/access-control/utils/permission-check.ts:1-187](), [apps/sim/lib/core/config/env-flags.ts:8-37]()

---

## Billing & Subscription Management {#15.3}

The Enterprise billing system integrates with Stripe to administer organization-level subscription plans and user seat allocations:

- Manages organization-wide subscriptions with dynamic seat counts and usage thresholds.
- Supports overage billing for seats above plan limits.
- Records usage events and processes billing updates through webhook pipelines.
- Enables querying of usage logs with pagination and filtering for usage analytics.
- Ensures that billing state gates enterprise-only features effectively.
  
For implementation details, subscription tiers, webhook integration, and seat licensing, see [Billing & Subscription Management](#15.3).

Sources:  
[apps/sim/lib/billing/core/usage.ts:79-94](), [apps/sim/lib/billing/core/billing.ts:1-3](), [apps/sim/hooks/queries/organization.ts:1-40]()

---

## Audit Logs & Admin Dashboard {#15.4}

Audit logging captures critical organizational events including security modifications, billing actions, and membership changes. Enterprise administrators get:

- A detailed event taxonomy defining auditable actions.
- API endpoints for querying and filtering audit log events.
- A dedicated admin dashboard UI for monitoring organizational activity and compliance.

For architecture, capture points, and admin APIs, see [Audit Logs & Admin Dashboard](#15.4).

Sources:  
[apps/sim/lib/billing/webhooks/invoices.ts:1-6]()

---

## Data Drains & Outbox {#15.5}

Data Drains facilitate continuous export of logs, telemetry, and metrics at scale:

- Uses cursor-based semantics for reliable and ordered data export.
- Employs NDJSON data formats optimized for bulk streaming.
- The outbox service ensures delivery guarantees and orderly processing.
- Supports multiple sources and destinations, enabling integrations with external analytics and SIEM services.

For detailed origins, sink destinations, cursor handling, and the outbox architecture, see [Data Drains & Outbox](#15.5).

---

## Data Retention & Cleanup {#15.6}

Enterprise offers configurable retention policies governed via:

- UI settings for log retention durations, soft delete enforcement, and task scheduling.
- Background jobs responsible for enforcing cleanup, removing expired or obsolete data.
- Integration with PII redaction pipelines to keep personal data safe during cleanup operations.

For specifics on settings, job scheduling, and cleanup flows, see [Data Retention & Cleanup](#15.6).

Sources:  
[apps/sim/ee/data-retention/components/data-retention-settings.tsx:61-192]()

---

## Session Policy & Org Security Policies {#15.7}

Focuses on organizational security policy enforceability:

- Session lifetime and idle timeout enforcement at the org level.
- Plan gating and caching/invalidation of session policies.
- Includes management APIs and UI for session and security policy configuration.

These capabilities complement Workspace Forking & Promotion features that allow:

- Copying workspace resources with lineage and ID remapping.
- Quota checks before fork creation.
- Background jobs to promote forked workspaces into live environments.

For full coverage, see [Session Policy & Org Security Policies](#15.7) and [Workspace Forking & Promotion](#15.8).

---

## SCIM Provisioning & Directory Sync {#15.9}

The SCIM subsystem enables automated identity provisioning and synchronization:

- Implements SCIM 2.0 compliant API routes secured via bearer tokens.
- Access gated by enterprise entitlement.
- Projects identity and group data for managed membership reconciliation.
- Repository layer for managing persistent SCIM state.
- Integrates into the settings UI for connection configuration.

For detailed route handling, authentication, data modeling, and sync logic, see [SCIM Provisioning & Directory Sync](#15.9).

---

## Access Requests & Approval Workflows {#15.10}

Manages enterprise access request lifecycles:

- Catalog of request types and targets.
- Authorization policies enforcing approval requirements.
- Impact preview workflows to analyze request consequences.
- Review and resolution interfaces with notification support.
- Repository and settings management backing the feature.
- Full API and UI routes for managing requests.

See [Access Requests & Approval Workflows](#15.10) for comprehensive documentation.

---

# Summary

The Enterprise Features suite in Sim Studio bolsters organizational security, governance, and scale. To learn more about each feature, consult the respective child pages listed below:

- [Single Sign-On (SSO)](#15.1)  
- [Access Control & Permission Groups](#15.2)  
- [Billing & Subscription Management](#15.3)  
- [Audit Logs & Admin Dashboard](#15.4)  
- [Data Drains & Outbox](#15.5)  
- [Data Retention & Cleanup](#15.6)  
- [Session Policy & Org Security Policies](#15.7)  
- [Workspace Forking & Promotion](#15.8)  
- [SCIM Provisioning & Directory Sync](#15.9)  
- [Access Requests & Approval Workflows](#15.10)  

---

# Code-Entity Association Diagrams

### Diagram 1: Enterprise Features to Key Code Entities

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        SSO["Single Sign-On (SSO)"]
        AccessControl["Access Control & Permission Groups"]
        Billing["Billing & Subscription Management"]
        AuditLogs["Audit Logs & Admin Dashboard"]
        DataDrains["Data Drains & Outbox"]
        DataRetention["Data Retention & Cleanup"]
        SessionPolicy["Session Policy & Org Security Policies"]
        WorkspaceForking["Workspace Forking & Promotion"]
        SCIM["SCIM Provisioning & Directory Sync"]
        AccessRequests["Access Requests & Approval Workflows"]
    end

    subgraph "Code_Entity_Space"
        SSO_Components["apps/sim/ee/sso/components/*"]
        SSO_API["apps/sim/app/api/auth/sso/register/route.ts"]
        SSO_Scripts["packages/db/scripts/register-sso-provider.ts"]

        AccessControl_Components["apps/sim/ee/access-control/components/*.tsx"]
        AC_FeatureFlag["apps/sim/lib/core/config/env-flags.ts:isAccessControlEnabled"]

        Billing_Core["apps/sim/lib/billing/core/*"]
        Billing_Constants["apps/sim/lib/billing/constants.ts"]
        Billing_Queries["apps/sim/hooks/queries/organization.ts"]

        Audit_Logging["apps/sim/lib/billing/webhooks/invoices.ts"]
        Audit_API["apps/sim/ee/admin/audit-log/*"]

        DataDrains_Feature["apps/sim/ee/data-drains/*"]
        DataOutbox_Service["apps/sim/ee/outbox/*"]

        DataRetention_UI["apps/sim/ee/data-retention/components/data-retention-settings.tsx"]
        DataRetention_Hooks["apps/sim/ee/data-retention/hooks/data-retention.ts"]

        SessionPolicy_Enforcement["apps/sim/ee/session-policy/*"]

        WorkspaceForking_Jobs["apps/sim/ee/workspace-fork/*"]

        SCIM_Subsystem["apps/sim/ee/scim/*"]
        AccessRequests_Subsystem["apps/sim/ee/access-requests/*"]
    end

    SSO --> SSO_Components
    SSO --> SSO_API
    SSO --> SSO_Scripts

    AccessControl --> AccessControl_Components
    AccessControl --> AC_FeatureFlag

    Billing --> Billing_Core
    Billing --> Billing_Constants
    Billing --> Billing_Queries

    AuditLogs --> Audit_Logging
    AuditLogs --> Audit_API

    DataDrains --> DataDrains_Feature
    DataDrains --> DataOutbox_Service

    DataRetention --> DataRetention_UI
    DataRetention --> DataRetention_Hooks

    SessionPolicy --> SessionPolicy_Enforcement

    WorkspaceForking --> WorkspaceForking_Jobs

    SCIM --> SCIM_Subsystem
    AccessRequests --> AccessRequests_Subsystem
```

Sources:  
[apps/sim/app/api/auth/sso/register/route.ts:1-184](), [packages/db/scripts/register-sso-provider.ts:1-218](), [apps/sim/lib/core/config/env-flags.ts:8-37](), [apps/sim/ee/access-control/components/access-control.tsx:1-120]()

---

### Diagram 2: SSO Feature Flow from User Request to Provider Storage

```mermaid
flowchart TD
    Request["User HTTP Request"] --> AuthSession["Auth: getSession()"]
    AuthSession -->|user.id| VerifyAccess["Check Enterprise Plan & Permissions"]

    VerifyAccess -->|Allowed| SSOConfigAPI["SSO Registration API (POST /api/auth/sso/register)"]
    SSOConfigAPI --> ValidateInput["Validate Request: ssoRegistrationContract"]
    ValidateInput --> NormalizeDomain["normalizeSSODomain()"]
    NormalizeDomain --> CheckDomainOwnership["Check domain ownership in ssoDomain table"]

    CheckDomainOwnership --> IfVerified{"Domain Verified?"}
    IfVerified -->|Yes| InsertProvider["Insert ssoProvider record in DB"]
    IfVerified -->|No| RejectRequest["Reject with SSO_DOMAIN_NOT_VERIFIED"]

    InsertProvider --> ReturnSuccess["Return success response"]
```

Sources:  
[apps/sim/app/api/auth/sso/register/route.ts:1-184](), [packages/db/scripts/register-sso-provider.ts:1-218]()

---

