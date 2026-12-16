<!-- source: DeepWiki mcp.deepwiki.com · repo daytonaio/daytona · page 10 Dashboard Interface · fetched 2026-11-19 -->

# Dashboard Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dashboard/src/App.tsx](apps/dashboard/src/App.tsx)
- [apps/dashboard/src/components/ErrorBoundaryFallback.tsx](apps/dashboard/src/components/ErrorBoundaryFallback.tsx)
- [apps/dashboard/src/components/LoadingFallback.tsx](apps/dashboard/src/components/LoadingFallback.tsx)
- [apps/dashboard/src/components/LoadingFallbackContent.tsx](apps/dashboard/src/components/LoadingFallbackContent.tsx)
- [apps/dashboard/src/components/SandboxTable/SandboxTableActions.tsx](apps/dashboard/src/components/SandboxTable/SandboxTableActions.tsx)
- [apps/dashboard/src/components/SandboxTable/SandboxTableHeader.tsx](apps/dashboard/src/components/SandboxTable/SandboxTableHeader.tsx)
- [apps/dashboard/src/components/SandboxTable/columns.tsx](apps/dashboard/src/components/SandboxTable/columns.tsx)
- [apps/dashboard/src/components/SandboxTable/filters/LabelFilter.tsx](apps/dashboard/src/components/SandboxTable/filters/LabelFilter.tsx)
- [apps/dashboard/src/components/SandboxTable/filters/SnapshotFilter.tsx](apps/dashboard/src/components/SandboxTable/filters/SnapshotFilter.tsx)
- [apps/dashboard/src/components/SandboxTable/index.tsx](apps/dashboard/src/components/SandboxTable/index.tsx)
- [apps/dashboard/src/components/SandboxTable/types.ts](apps/dashboard/src/components/SandboxTable/types.ts)
- [apps/dashboard/src/components/Sidebar.tsx](apps/dashboard/src/components/Sidebar.tsx)
- [apps/dashboard/src/components/sandboxes/SandboxTerminalTab.tsx](apps/dashboard/src/components/sandboxes/SandboxTerminalTab.tsx)
- [apps/dashboard/src/components/sandboxes/SandboxVncTab.tsx](apps/dashboard/src/components/sandboxes/SandboxVncTab.tsx)
- [apps/dashboard/src/components/ui/alert-dialog.tsx](apps/dashboard/src/components/ui/alert-dialog.tsx)
- [apps/dashboard/src/enums/RoutePath.ts](apps/dashboard/src/enums/RoutePath.ts)
- [apps/dashboard/src/lib/lazy.ts](apps/dashboard/src/lib/lazy.ts)
- [apps/dashboard/src/main.tsx](apps/dashboard/src/main.tsx)
- [apps/dashboard/src/pages/AccountSettings.tsx](apps/dashboard/src/pages/AccountSettings.tsx)
- [apps/dashboard/src/pages/Dashboard.tsx](apps/dashboard/src/pages/Dashboard.tsx)
- [apps/dashboard/src/pages/Sandboxes.tsx](apps/dashboard/src/pages/Sandboxes.tsx)

</details>



The Dashboard Interface is the web-based user interface for the Daytona platform, implemented as a React/TypeScript single-page application (SPA). It provides a graphical interface for managing sandboxes, snapshots, registries, volumes, organizations, and other platform resources. The dashboard serves as an alternative to the CLI and SDK interfaces for users who prefer visual interactions.

For SDK-based interactions, see [Using the SDK](#3.1). For CLI usage, see [Using the CLI](#3.3). For REST API details, see [API Overview](#9.1).

## Application Architecture

The dashboard is built as a modern React SPA with the following architectural layers:

```mermaid
graph TB
    subgraph "Browser"
        Router["React Router<br/>RoutePath enum"]
        App["App.tsx<br/>Route definitions"]
        Dashboard["Dashboard.tsx<br/>Layout container"]

        subgraph "Layout Components"
            Sidebar["Sidebar.tsx<br/>Navigation menu"]
            CommandPalette["CommandPalette<br/>Keyboard shortcuts"]
            Banners["AnnouncementBanner<br/>PrivacyBanner"]
        end

        subgraph "Page Components"
            Sandboxes["Sandboxes.tsx"]
            Snapshots["Snapshots.tsx"]
            Settings["OrganizationSettings.tsx"]
            Keys["Keys.tsx"]
            Others["Other pages..."]
        end

        subgraph "Context Providers"
            ApiProvider["ApiProvider.tsx<br/>API client context"]
            OrgProvider["OrganizationsProvider.tsx<br/>SelectedOrganizationProvider.tsx"]
            NotifProvider["NotificationSocketProvider.tsx"]
            ThemeProvider["ThemeContext.tsx"]
        end
    end

    subgraph "External Services"
        API["Daytona API<br/>Port 3000"]
        OIDC["OIDC Provider<br/>OAuth2 + PKCE"]
        PostHog["PostHog Analytics"]
        Pylon["Pylon Support Chat"]
    end

    Router --> App
    App --> Dashboard
    Dashboard --> Sidebar
    Dashboard --> CommandPalette
    Dashboard --> Banners
    Dashboard --> Sandboxes
    Dashboard --> Snapshots
    Dashboard --> Settings
    Dashboard --> Keys
    Dashboard --> Others

    App --> ApiProvider
    App --> OrgProvider
    App --> NotifProvider
    App --> ThemeProvider

    ApiProvider --> API
    App --> OIDC
    Dashboard --> PostHog
    Dashboard --> Pylon
```

**Sources:** [apps/dashboard/src/App.tsx:132-159](), [apps/dashboard/src/pages/Dashboard.tsx:130-151](), [apps/dashboard/src/components/Sidebar.tsx:91-133](), [apps/dashboard/src/providers/ApiProvider.tsx]()

### Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Framework | React 18 with TypeScript | UI component library and type safety |
| Routing | React Router v6 | Client-side navigation and nested routing |
| State Management | React Context + TanStack Query | Global state and server state management |
| Authentication | react-oidc-context | OAuth2/OIDC integration with PKCE |
| API Client | @daytona/api-client | Auto-generated from OpenAPI specification |
| UI Components | shadcn/ui + Tailwind CSS | Customizable component library and utility CSS |
| Build Tool | Vite | Fast development server and production bundling |
| Analytics | PostHog | Product analytics and feature flag management |

**Sources:** [apps/dashboard/src/providers/ApiProvider.tsx](), [apps/dashboard/src/App.tsx:84-104](), [apps/dashboard/src/vite-env.d.ts:6-15]()

## Routing and Navigation

### Route Structure

The dashboard uses a hierarchical routing structure defined in the `RoutePath` enum:

```mermaid
graph LR
    Root["/"]
    Landing["/"]
    Dashboard["/dashboard"]

    Sandboxes["/dashboard/sandboxes"]
    SandboxDetails["/dashboard/sandboxes/:sandboxId"]
    Snapshots["/dashboard/snapshots"]
    Registries["/dashboard/registries"]
    Volumes["/dashboard/volumes"]
    AuditLogs["/dashboard/audit-logs"]

    Settings["/dashboard/settings"]
    Keys["/dashboard/keys"]
    Members["/dashboard/members"]
    Limits["/dashboard/limits"]
    Webhooks["/dashboard/webhooks"]

    Regions["/dashboard/regions"]
    Runners["/dashboard/runners"]

    BillingSpending["/dashboard/billing/spending"]
    BillingWallet["/dashboard/billing/wallet"]

    AccountSettings["/dashboard/user/account-settings"]
    Invitations["/dashboard/user/invitations"]
    Onboarding["/dashboard/onboarding"]

    Root --> Landing
    Root --> Dashboard
    Dashboard --> Sandboxes
    Dashboard --> SandboxDetails
    Dashboard --> Snapshots
    Dashboard --> Registries
    Dashboard --> Volumes
    Dashboard --> AuditLogs
    Dashboard --> Settings
    Dashboard --> Keys
    Dashboard --> Members
    Dashboard --> Limits
    Dashboard --> Webhooks
    Dashboard --> Regions
    Dashboard --> Runners
    Dashboard --> BillingSpending
    Dashboard --> BillingWallet
    Dashboard --> AccountSettings
    Dashboard --> Invitations
    Dashboard --> Onboarding
```

**Sources:** [apps/dashboard/src/enums/RoutePath.ts:10-48]()

### Protected Routes and Access Control

Routes are protected using wrapper components that enforce permissions and feature flags:

| Wrapper Component | Purpose | Example Usage |
|------------------|---------|---------------|
| `RequiredPermissionsOrganizationPageWrapper` | Enforces RBAC permissions | Volumes page requires `READ_VOLUMES` |
| `OwnerAccessOrganizationPageWrapper` | Restricts to organization owners | Limits and Billing pages |
| `RequiredFeatureFlagWrapper` | Restricts access based on feature flags | Organization Infrastructure pages |

**Sources:** [apps/dashboard/src/App.tsx:171-205](), [apps/dashboard/src/components/Sidebar.tsx:116-130]()

## Sidebar Navigation

The `Sidebar` component provides the primary navigation interface, organized into collapsible groups. The visibility of certain items is dynamically controlled based on user permissions and enabled feature flags.

```mermaid
graph TD
    SidebarComponent["Sidebar (apps/dashboard/src/components/Sidebar.tsx)"]
    SidebarHeader["SidebarHeader"]
    AnimatedLogo["AnimatedLogo"]
    OrganizationPicker["OrganizationPicker"]
    SidebarContent["SidebarContent"]
    SidebarMenu["SidebarMenu"]

    Group1["Main Navigation Group"]
    SandboxItem["Sandboxes (RoutePath.SANDBOXES)"]
    SnapshotItem["Snapshots (RoutePath.SNAPSHOTS)"]
    RegistryItem["Registries (RoutePath.REGISTRIES)"]
    VolumeItem["Volumes (RoutePath.VOLUMES)"]
    AuditLogsItem["Audit Logs (RoutePath.AUDIT_LOGS)"]

    Group2["Settings Group"]
    APIKeysItem["API Keys (RoutePath.KEYS)"]
    WebhooksItem["Webhooks (RoutePath.WEBHOOKS)"]
    LimitsItem["Limits (RoutePath.LIMITS)"]
    MembersItem["Members (RoutePath.MEMBERS)"]
    SettingsItem["Settings (RoutePath.SETTINGS)"]

    Group3["Billing Group"]
    SpendingItem["Spending (RoutePath.BILLING_SPENDING)"]
    WalletItem["Wallet (RoutePath.BILLING_WALLET)"]

    Group4["Infrastructure Group"]
    RegionsItem["Regions (RoutePath.REGIONS)"]
    RunnersItem["Runners (RoutePath.RUNNERS)"]

    SidebarFooter["SidebarFooter"]
    VersionInfo["Version Info"]

    SidebarComponent --> SidebarHeader
    SidebarHeader --> AnimatedLogo
    SidebarHeader --> OrganizationPicker
    SidebarComponent --> SidebarContent
    SidebarContent --> SidebarMenu
    SidebarMenu --> Group1
    Group1 --> SandboxItem
    Group1 --> SnapshotItem
    Group1 --> RegistryItem
    Group1 --> VolumeItem{{"if authenticatedUserHasPermission(READ_VOLUMES)"}}
    Group1 --> AuditLogsItem{{"if authenticatedUserHasPermission(READ_AUDIT_LOGS)"}}

    SidebarMenu --> Group2
    Group2 --> APIKeysItem
    Group2 --> WebhooksItem
    Group2 --> LimitsItem{{"if authenticatedUserOrganizationMember?.role === OWNER"}}
    Group2 --> MembersItem
    Group2 --> SettingsItem

    SidebarMenu --> Group3{{"if billingEnabled && authenticatedUserOrganizationMember?.role === OWNER"}}
    Group3 --> SpendingItem
    Group3 --> WalletItem

    SidebarMenu --> Group4{{"if orgInfraEnabled"}}
    Group4 --> RegionsItem
    Group4 --> RunnersItem{{"if authenticatedUserHasPermission(READ_RUNNERS)"}}

    SidebarComponent --> SidebarFooter
    SidebarFooter --> VersionInfo
```

**Sources:** [apps/dashboard/src/components/Sidebar.tsx:91-240]()

## Command Palette

The command palette provides keyboard-driven navigation and actions. It is accessible via `Cmd+K` (Mac) or `Ctrl+K` (Windows/Linux).

### Command Registration Architecture

Commands are registered dynamically by components using the `useRegisterCommands` hook.

| Command Group | Purpose | Example Commands |
|---------------|---------|------------------|
| **Navigation** | Navigate between pages | "Go to Sandboxes", "Go to Snapshots" |
| **Organization**| Organization management | "Copy Organization ID", "Switch to [Org Name]" |
| **Help** | External resources | "Open Slack", "Open Docs", "Search Docs" |
| **Global** | App-wide settings | "Toggle Theme" |

**Sources:** [apps/dashboard/src/components/Sidebar.tsx:79-99](), [apps/dashboard/src/pages/Dashboard.tsx:31-71](), [apps/dashboard/src/components/Organizations/OrganizationPicker.tsx:27-67]()

## Feature Details

The dashboard functionality is split across several key areas:

### [Dashboard Overview and Navigation](#10.1)
Covers the high-level layout, including the sidebar, top announcement banners, and the command palette for global search and navigation.
For details, see [Dashboard Overview and Navigation](#10.1).

### [Managing Sandboxes in Dashboard](#10.2)
Focuses on the core workflow of creating sandboxes from snapshots or images, monitoring their state (starting, running, stopped), and managing their lifecycle through the web UI. The `Sandboxes.tsx` page [apps/dashboard/src/pages/Sandboxes.tsx]() is central to this functionality, utilizing the `SandboxTable` component [apps/dashboard/src/components/SandboxTable/index.tsx]() for displaying and interacting with sandboxes. Actions such as starting, stopping, deleting, archiving, and recovering sandboxes are handled via `SandboxTableActions` [apps/dashboard/src/components/SandboxTable/SandboxTableActions.tsx]().
For details, see [Managing Sandboxes in Dashboard](#10.2).

### [Organization Settings and Configuration](#10.3)
Explains how to manage organization-level settings, invite and manage members, configure resource limits, and set up billing.
For details, see [Organization Settings and Configuration](#10.3).

### [Analytics and Observability](#10.4)
Details the observability features available in the dashboard, including audit logs for security compliance and usage metrics for resource monitoring.
For details, see [Analytics and Observability](#10.4).

## Configuration

The dashboard behavior is influenced by environment variables and server-side config.

| Variable | Description |
|----------|-------------|
| `VITE_API_URL` | Base URL for the Daytona API |
| `VITE_ALGOLIA_APP_ID` | Application ID for documentation search |
| `billingEnabled` | Prop passed to Sidebar to toggle billing visibility |

**Sources:** [apps/dashboard/.env:1-5](), [apps/dashboard/src/components/Sidebar.tsx:91]()

---

