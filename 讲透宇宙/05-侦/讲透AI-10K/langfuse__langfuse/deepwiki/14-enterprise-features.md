<!-- source: DeepWiki mcp.deepwiki.com · repo langfuse/langfuse · page 14 Enterprise Features · fetched 2026-11-19 -->

# Enterprise Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/__tests__/server/admin-org-context-trpc.servertest.ts](web/src/__tests__/server/admin-org-context-trpc.servertest.ts)
- [web/src/__tests__/server/unit/cloudBillingRouter.servertest.ts](web/src/__tests__/server/unit/cloudBillingRouter.servertest.ts)
- [web/src/ee/features/billing/components/BillingDiscountView.tsx](web/src/ee/features/billing/components/BillingDiscountView.tsx)
- [web/src/ee/features/billing/components/BillingInvoiceTable.tsx](web/src/ee/features/billing/components/BillingInvoiceTable.tsx)
- [web/src/ee/features/billing/components/BillingSettings.tsx](web/src/ee/features/billing/components/BillingSettings.tsx)
- [web/src/ee/features/billing/components/BillingUsageChart.tsx](web/src/ee/features/billing/components/BillingUsageChart.tsx)
- [web/src/ee/features/billing/server/cloudBillingRouter.ts](web/src/ee/features/billing/server/cloudBillingRouter.ts)
- [web/src/ee/features/billing/utils/isCloudBilling.ts](web/src/ee/features/billing/utils/isCloudBilling.ts)
- [web/src/ee/features/billing/utils/isCloudBillingEnabled.ts](web/src/ee/features/billing/utils/isCloudBillingEnabled.ts)
- [web/src/features/mcp/server/dashboardWidgets/tools/createDashboardWidget.ts](web/src/features/mcp/server/dashboardWidgets/tools/createDashboardWidget.ts)
- [web/src/features/organizations/hooks.ts](web/src/features/organizations/hooks.ts)
- [web/src/features/projects/hooks.ts](web/src/features/projects/hooks.ts)

</details>



## Purpose and scope

This page gives a high-level map of Langfuse’s enterprise and cloud-specific capabilities. Billing is the area directly represented in the supplied code excerpts; SCIM provisioning, the Admin API, and audit logs are included here as navigation topics, with implementation detail deferred to the child pages.

Sources: [web/src/ee/features/billing/components/BillingSettings.tsx:2-3](), [web/src/ee/features/billing/server/cloudBillingRouter.ts:11-15]()

## Enterprise feature overview

The billing UI is organized around an organization: `BillingSettings` checks the `langfuseCloudBilling:CRUD` access scope, cloud-region availability, and the `cloud-billing` entitlement before requesting usage. It also conditionally displays spend alerts when the organization has an active subscription and the `cloud-spend-alerts` entitlement. [web/src/ee/features/billing/components/BillingSettings.tsx:23-57]() [web/src/ee/features/billing/components/BillingSettings.tsx:91-122]()

The server-side `cloudBillingRouter` applies organization access and entitlement checks to billing procedures, resolves a billing service for the organization, and records a checkout action through `auditLog`. For detail on plans, usage metering, spend alerts, and related billing behavior, see [Billing & Entitlements](#14.1). For SCIM provisioning and administrative organization and project APIs, see [SCIM & Admin API](#14.2). [web/src/ee/features/billing/server/cloudBillingRouter.ts:35-75]() [web/src/ee/features/billing/server/cloudBillingRouter.ts:85-125]()

Sources: [web/src/ee/features/billing/components/BillingSettings.tsx:23-57](), [web/src/ee/features/billing/components/BillingSettings.tsx:91-122](), [web/src/ee/features/billing/server/cloudBillingRouter.ts:35-75](), [web/src/ee/features/billing/server/cloudBillingRouter.ts:85-125]()

### Enterprise capabilities at a glance

| Area | Role in the enterprise feature set | Detail |
|---|---|---|
| Billing and entitlements | Organization billing UI and server procedures are gated by access, entitlement, and cloud-availability checks. [web/src/ee/features/billing/components/BillingSettings.tsx:23-57]() [web/src/ee/features/billing/server/cloudBillingRouter.ts:43-75]() | [Billing & Entitlements](#14.1) |
| SCIM and Admin API | Provisioning and administrative APIs are covered by the dedicated child page. | [SCIM & Admin API](#14.2) |
| Audit logs | The billing checkout mutation invokes `auditLog` with organization and action context. [web/src/ee/features/billing/server/cloudBillingRouter.ts:117-124]() | [SCIM & Admin API](#14.2) |
| Cloud capabilities | The client checks for a configured cloud region; the billing router also checks whether cloud billing is enabled. [web/src/features/organizations/hooks.ts:49-63]() [web/src/ee/features/billing/server/cloudBillingRouter.ts:55-68]() | [Billing & Entitlements](#14.1) |

Sources: [web/src/ee/features/billing/components/BillingSettings.tsx:23-57](), [web/src/ee/features/billing/server/cloudBillingRouter.ts:43-75](), [web/src/ee/features/billing/server/cloudBillingRouter.ts:117-124](), [web/src/features/organizations/hooks.ts:49-63]()

### From organization settings to billing code

This diagram connects the billing concepts visible in the UI with their code entities.

```mermaid
flowchart LR
    OrgSettings["Organization billing settings"] --> BillingSettings["BillingSettings"]
    BillingSettings --> AccessCheck["useHasOrganizationAccess"]
    BillingSettings --> EntitlementCheck["useHasEntitlement"]
    BillingSettings --> RegionCheck["useIsCloudBillingAvailable"]
    BillingSettings --> UsageQuery["api.cloudBilling.getUsage.useQuery"]
    UsageQuery --> CloudBillingRouter["cloudBillingRouter"]
    CloudBillingRouter --> ServiceResolver["resolveBillingService"]
```

Sources: [web/src/ee/features/billing/components/BillingSettings.tsx:4-20](), [web/src/ee/features/billing/components/BillingSettings.tsx:23-57](), [web/src/ee/features/billing/server/cloudBillingRouter.ts:35-75]()

### From cloud availability to billing enforcement

The client-side region hook and server-side billing check are separate code entities: the client uses `useLangfuseCloudRegion`, while the server’s `cloudBillingRouter` checks `isCloudBillingEnabled` before cloud billing operations.

```mermaid
flowchart LR
    CloudRegionEnv["env.NEXT_PUBLIC_LANGFUSE_CLOUD_REGION"] --> UseLangfuseCloudRegion["useLangfuseCloudRegion"]
    UseLangfuseCloudRegion --> IsCloudBillingAvailable["useIsCloudBillingAvailable"]
    IsCloudBillingAvailable --> BillingSettings["BillingSettings"]
    BillingRequest["cloudBillingRouter procedure"] --> IsCloudBillingEnabled["isCloudBillingEnabled"]
    IsCloudBillingEnabled -->| "enabled" | ResolveBillingService["resolveBillingService"]
    IsCloudBillingEnabled -->| "disabled" | PreconditionFailed["TRPCError(PRECONDITION_FAILED)"]
```

Sources: [web/src/features/organizations/hooks.ts:49-63](), [web/src/ee/features/billing/utils/isCloudBilling.ts:1-14](), [web/src/ee/features/billing/server/cloudBillingRouter.ts:55-75](), [web/src/ee/features/billing/server/cloudBillingRouter.ts:97-115]()

## Billing & Entitlements

The `BillingSettings` component [web/src/ee/features/billing/components/BillingSettings.tsx:23-126]() presents usage, plan-period information, billing actions, invoices, and—when entitled and subscribed—spend-alert controls. Its usage query is enabled only when an organization is present, cloud billing is available, the organization has the billing entitlement, and the user has billing access. [web/src/ee/features/billing/components/BillingSettings.tsx:23-57]() [web/src/ee/features/billing/components/BillingSettings.tsx:91-122]()

The server router `cloudBillingRouter` [web/src/ee/features/billing/server/cloudBillingRouter.ts:36-430]() supports subscription information and subscription mutations through a resolved billing service, with organization-access and entitlement checks. For the detailed billing integration, plans, usage metering, spend alerts, free-tier behavior, SFDC sync, and entitlements system, see [Billing & Entitlements](#14.1). [web/src/ee/features/billing/server/cloudBillingRouter.ts:35-75]() [web/src/ee/features/billing/server/cloudBillingRouter.ts:85-115]()

Sources: [web/src/ee/features/billing/components/BillingSettings.tsx:23-126](), [web/src/ee/features/billing/components/BillingSettings.tsx:23-57](), [web/src/ee/features/billing/components/BillingSettings.tsx:91-122](), [web/src/ee/features/billing/server/cloudBillingRouter.ts:36-430](), [web/src/ee/features/billing/server/cloudBillingRouter.ts:35-75](), [web/src/ee/features/billing/server/cloudBillingRouter.ts:85-115]()

## SCIM & Admin API

SCIM provisioning and the Admin API are grouped as the organization-administration area of enterprise features. Their endpoints and behavior are documented in the child page; see [SCIM & Admin API](#14.2).

Sources: [web/src/features/organizations/hooks.ts:10-16](), [web/src/features/projects/hooks.ts:7-15]()

## Audit logs

The supplied billing router records a checkout action with organization context using `auditLog`. The wider audit-log model and viewer are outside the provided code excerpts; see [SCIM & Admin API](#14.2) for the related administration topic. [web/src/ee/features/billing/server/cloudBillingRouter.ts:117-124]()

Sources: [web/src/ee/features/billing/server/cloudBillingRouter.ts:117-124]()

## Cloud-specific capabilities

Cloud billing availability is tied to cloud-region configuration: `useLangfuseCloudRegion` [web/src/features/organizations/hooks.ts:49-63]() reports whether a region is configured, and `useIsCloudBillingAvailable` [web/src/ee/features/billing/utils/isCloudBilling.ts:3-14]() uses that result to determine whether billing features should be shown. On the server, `cloudBillingRouter` [web/src/ee/features/billing/server/cloudBillingRouter.ts:36-430]() returns a null-style subscription response when cloud billing is disabled and rejects billing mutations with a precondition error. [web/src/ee/features/billing/server/cloudBillingRouter.ts:55-68]() [web/src/ee/features/billing/server/cloudBillingRouter.ts:97-103]()

The billing page also presents organization usage and subscription-related information, and conditionally renders invoice history and spend alerts. For implementation detail, see [Billing & Entitlements](#14.1). [web/src/ee/features/billing/components/BillingSettings.tsx:91-122]()

Sources: [web/src/features/organizations/hooks.ts:49-63](), [web/src/ee/features/billing/utils/isCloudBilling.ts:3-14](), [web/src/ee/features/billing/server/cloudBillingRouter.ts:36-430](), [web/src/ee/features/billing/server/cloudBillingRouter.ts:55-68](), [web/src/ee/features/billing/server/cloudBillingRouter.ts:97-103](), [web/src/ee/features/billing/components/BillingSettings.tsx:91-122]()

---

