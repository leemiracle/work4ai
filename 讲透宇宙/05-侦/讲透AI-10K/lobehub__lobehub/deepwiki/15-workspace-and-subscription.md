<!-- source: DeepWiki mcp.deepwiki.com · repo lobehub/lobehub · page 15 Workspace and Subscription · fetched 2026-11-19 -->

# Workspace and Subscription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [locales/en-US/setting.json](locales/en-US/setting.json)
- [locales/en-US/subscription.json](locales/en-US/subscription.json)
- [locales/zh-CN/setting.json](locales/zh-CN/setting.json)
- [locales/zh-CN/subscription.json](locales/zh-CN/subscription.json)
- [packages/locales/src/default/setting.ts](packages/locales/src/default/setting.ts)
- [packages/locales/src/default/subscription.ts](packages/locales/src/default/subscription.ts)

</details>



The LobeHub platform implements a multi-tenant workspace system combined with a comprehensive subscription and billing framework. This infrastructure ensures data isolation and secure collaboration while providing flexible management of subscriptions, credit balances, and usage controls.

---

## Workspace System Overview

Workspaces are the primary organizational and isolation unit within LobeHub. Each significant entity such as AI agents, topics, threads, files, and knowledge bases is scoped under a workspace via a `workspace_id` field, enforcing strict multi-tenancy boundaries between different teams or personal projects [docs/development/database-schema.dbml:10-40](). 

Routing reflects this scoping by using a `[workspaceSlug]` dynamic segment, enabling clean URLs like `/{workspaceSlug}/agent/...` which isolate user navigation and UI context to a specific workspace. The workspace-aware route prefixing respects personal-only and reserved route segments to avoid conflicts with account-level paths [src/features/Workspace/workspaceAwarePath.ts:1-125](), [src/features/Workspace/__tests__/workspaceAwarePath.test.ts:1-133]().

Role-Based Access Control (RBAC) governs workspace membership and permissions, implemented through tables and schemas like `workspaces` and `workspace_members` [packages/database/src/schemas/workspace.ts:1-40](), [packages/database/src/schemas/rbac.ts:1-30]().

### Workspace Scoping Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        WS["Workspace Container"]
        WM["Workspace Members"]
        A["AI Agents"]
        KB["Knowledge Base"]
    end

    subgraph "Code Entity Space"
        DB_WS["workspaces Table"]
        DB_WM["workspace_members Table"]
        DB_A["agents Table"]
        DB_KB["knowledge_bases Table"]
    end

    WS --> DB_WS
    WM --> DB_WM
    A --> DB_A
    KB --> DB_KB

    DB_WS -- "scopes" --> DB_A
    DB_WS -- "scopes" --> DB_KB
    DB_WM -- "joins" --> DB_WS
```
Sources:  
[docs/development/database-schema.dbml:10-40](), [packages/database/src/schemas/workspace.ts:1-40](), [packages/database/src/schemas/rbac.ts:1-30](), [src/features/Workspace/workspaceAwarePath.ts:1-125]()

For detailed documentation on workspace tables, routing, RBAC roles, settings UI, and invitations, see [Workspace Management](#15.1).

---

## Subscription and Billing Concepts

LobeHub provides a dual-credit system to efficiently handle resource consumption and billing:

- **Subscription Credits**: These are recurring monthly credits included with paid subscription plans. Subscription credits are consumed on priority for API usage and feature accesses [packages/locales/src/default/subscription.ts:7-8]().
  
- **Top-up Credits**: Non-expiring credits that can be manually purchased or replenished automatically through auto-top-up rules when subscription credits are exhausted [packages/locales/src/default/subscription.ts:2-5]().

Workspace owners and administrators can manage subscription plans, billing history, payment methods, and usage monitoring per-member and per-agent basis [locales/zh-CN/subscription.json:137-140]().

### Billing and Credit Flow Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        SC["Subscription Credits"]
        TC["Top-up Credits"]
        BU["Usage Tracking"]
        BI["Billing Invoices"]
    end

    subgraph "Code Entity Space"
        L_SC["subscription.ts:plansUsage"]
        L_TC["subscription.ts:creditBalance"]
        S_BU["Usage Tracking Service"]
        S_BI["Billing Router"]
    end

    SC --> L_SC
    TC --> L_TC
    BU --> S_BU
    BI --> S_BI

    S_BU -- "consumes first" --> L_SC
    S_BU -- "fallback" --> L_TC
    S_BI -- "generates" --> L_SC
```
Sources:  
[packages/locales/src/default/subscription.ts:1-125](), [locales/en-US/subscription.json:1-105](), [locales/zh-CN/subscription.json:1-143]()

For detailed documentation on plans, credit balance management, billing history, payment methods, and backend routers, see [Subscription and Billing](#15.2).

---

## Workspace Scope in Routing and UI

To maintain consistent context and data isolation, the platform enforces workspace scoping in routing paths and UI navigation:

- The function `buildWorkspaceAwarePath(to, activeSlug, options?)` prepends workspace slugs to navigational paths unless the path is marked personal-only or already prefixed [src/features/Workspace/workspaceAwarePath.ts:121-125]().
  
- Reserved top-level segments such as `/settings`, `/me`, `/share`, and `/invite` remain unprefixed to indicate personal context.

- The workspace slug from the URL is synchronized with application state via `useWorkspaceUrlSync` to activate the corresponding workspace context [src/features/Workspace/useWorkspaceUrlSync.ts:50-73]().

Sources:  
[src/features/Workspace/workspaceAwarePath.ts:1-125](), [src/features/Workspace/useWorkspaceUrlSync.ts:50-73]()

---

## Workspace Settings UI Categories

Settings related to workspaces and subscriptions are organized for users based on permissions:

- **Account-level tabs** are always accessible and follow the user context but are mirrored within workspace routes [src/features/WorkspaceSetting/hooks/useCategory.tsx:50-190]().
- **Workspace General and Admin tabs** cover workspace details, member management, audit logs, and devices.
- **Subscription-related tabs** include plan selection, usage reports, and billing history.

Sources:  
[src/features/WorkspaceSetting/hooks/useCategory.tsx:50-194]()

---

## Summary Table of Key Code Entities

| Entity                | Description                                              | Location                                     |
|-----------------------|----------------------------------------------------------|----------------------------------------------|
| `workspaces`          | Table defining workspace containers                      | [packages/database/src/schemas/workspace.ts]()     |
| `workspace_members`   | Join table linking users to workspaces with roles       | [packages/database/src/schemas/workspace.ts]()     |
| `buildWorkspaceAwarePath` | Function to generate workspace-scoped navigation paths | [src/features/Workspace/workspaceAwarePath.ts]() |
| Role-Based Access Control | RBAC roles and permissions on workspace members       | [packages/database/src/schemas/rbac.ts]()           |
| Subscription Credits  | Monthly recurring credits in subscription plans          | [packages/locales/src/default/subscription.ts:7-8]()|
| Top-up Credits        | Purchased credits usable when subscription credits empty | [packages/locales/src/default/subscription.ts:2-5]()|

Sources:  
[docs/development/database-schema.dbml:10-40](), [packages/database/src/schemas/workspace.ts:1-40](), [packages/database/src/schemas/rbac.ts:1-30](), [src/features/Workspace/workspaceAwarePath.ts:1-125](), [packages/locales/src/default/subscription.ts:1-125]()

---

