<!-- source: DeepWiki mcp.deepwiki.com · repo onecli/onecli · extra page Dashboard User Interface · fetched 2026-11-16 -->

# Dashboard User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mise.toml](.mise.toml)
- [apps/web/src/app/(dashboard)/_components/dashboard-header.tsx](apps/web/src/app/(dashboard)/_components/dashboard-header.tsx)
- [apps/web/src/app/(dashboard)/_components/dashboard-sidebar.tsx](apps/web/src/app/(dashboard)/_components/dashboard-sidebar.tsx)
- [apps/web/src/app/(dashboard)/_components/get-started-button.tsx](apps/web/src/app/(dashboard)/_components/get-started-button.tsx)
- [apps/web/src/app/(dashboard)/_components/page-header.tsx](apps/web/src/app/(dashboard)/_components/page-header.tsx)
- [apps/web/src/app/(dashboard)/layout.tsx](apps/web/src/app/(dashboard)/layout.tsx)
- [apps/web/src/lib/dashboard/org-switcher.tsx](apps/web/src/lib/dashboard/org-switcher.tsx)
- [apps/web/src/lib/nav-config.ts](apps/web/src/lib/nav-config.ts)
- [packages/api/src/apps/app-permissions/types.ts](packages/api/src/apps/app-permissions/types.ts)
- [packages/db/prisma/migrations/20260404124759_add_cli_auth_sessions/migration.sql](packages/db/prisma/migrations/20260404124759_add_cli_auth_sessions/migration.sql)
- [packages/ui/src/styles/globals.css](packages/ui/src/styles/globals.css)

</details>



## Purpose and Scope

This page details the implementation of the OneCLI web dashboard user interface, focusing on layout composition, the sidebar and header shells, organization and workspace switchers, navigation configuration, theme and global CSS styling, and integration with shared `@onecli/ui` components.

---

## Dashboard Layout and Shell Architecture

The core layout for all dashboard routes is implemented in `DashboardLayout` [apps/web/src/app/(dashboard)/layout.tsx:17-155](). It verifies user authentication, initializes session state, and checks for workspace or organization redirects before rendering the dashboard shell.

The shell wraps content inside `SidebarProvider` [apps/web/src/app/(dashboard)/layout.tsx:125](), incorporating `DashboardSidebar` [apps/web/src/app/(dashboard)/layout.tsx:129]() and `DashboardHeader` [apps/web/src/app/(dashboard)/layout.tsx:132](). Special view modes—such as settings sub-navigation (`isSettings`) and full-height agent chat views (`isAgentPage`)—conditionally omit standard layout constraints to fit specialized panes [apps/web/src/app/(dashboard)/layout.tsx:34-39]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RootLayout["Dashboard Layout Shell"]
        AuthVerification["Authentication & Session Check"]
        SettingsPane["Settings Sub-Navigation Pane"]
        AgentCanvas["Agent Chat Full-Height Canvas"]
    end

    subgraph "CodeEntitySpace"
        DashboardLayout["DashboardLayout (apps/web/src/app/(dashboard)/layout.tsx)"]
        ApiFetch["apiFetch('/v1/auth/session')"]
        SettingsNav["SettingsNav (apps/web/src/lib/nav-config.ts)"]
        IsAgentPage["isAgentPagePath (apps/web/src/lib/navigation.ts)"]
    end

    RootLayout --> DashboardLayout
    AuthVerification --> ApiFetch
    SettingsPane --> SettingsNav
    AgentCanvas --> IsAgentPage
```

**Sources:** [apps/web/src/app/(dashboard)/layout.tsx:17-155](), [apps/web/src/lib/nav-config.ts:39-69]()

---

## Navigation Configuration and Switchers

Navigation items and workspace configurations are centrally managed in `nav-config.ts` [apps/web/src/lib/nav-config.ts:1-228](). The configuration adapts dynamically based on deployment environment capabilities (`CAPS`) and runtime entitlements (`NavEntitlement`, `NavAvailability`) [apps/web/src/lib/nav-config.ts:48-62]().

- **Workspace Navigation**: Generated via `workspaceNavItems`, exposing routes for Overview, Connections, Activity, and Workspace Settings [apps/web/src/lib/nav-config.ts:83-105]().
- **Organization Navigation**: Generated via `getNavItems`, provisioning routes for Workspaces, Global Connections, Global Policy, Channels, Skills, and administrative groups (Members, Groups, Usage, Billing, Organization Settings) [apps/web/src/lib/nav-config.ts:107-166]().
- **Organization Switcher**: The `OrgSwitcher` component utilizes `@onecli/ui/components/dropdown-menu` [apps/web/src/lib/dashboard/org-switcher.tsx:24-47]() combined with `useActiveOrg` [apps/web/src/lib/dashboard/use-active-org.tsx] to manage multi-tenant context switches.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        OrgDropdown["Organization Switcher Dropdown"]
        WorkspaceNav["Workspace Navigation Builder"]
        OrgNav["Organization Navigation Builder"]
    end

    subgraph "CodeEntitySpace"
        OrgSwitcher["OrgSwitcher (apps/web/src/lib/dashboard/org-switcher.tsx)"]
        WorkspaceNavItems["workspaceNavItems (apps/web/src/lib/nav-config.ts)"]
        GetNavItems["getNavItems (apps/web/src/lib/nav-config.ts)"]
    end

    OrgDropdown --> OrgSwitcher
    WorkspaceNav --> WorkspaceNavItems
    OrgNav --> GetNavItems
```

**Sources:** [apps/web/src/lib/nav-config.ts:83-166](), [apps/web/src/lib/dashboard/org-switcher.tsx:13-49]()

---

## Theme, Global CSS, and Animations

The visual theme and layout styling are defined in `packages/ui/src/styles/globals.css` [packages/ui/src/styles/globals.css:1-227](). Tailwind v4 `@theme` directives establish custom animations such as `--animate-shimmer` (used for live-activity captions) and `--animate-pulse-ring` (used for installation beacons) [packages/ui/src/styles/globals.css:23-50]().

Color schemes support both light and dark modes using OKLCH color tokens and CSS variables [packages/ui/src/styles/globals.css:53-130](). The OneCLI brand color (`--brand: #14994c`) is explicitly configured for active sidebar states and brand buttons [packages/ui/src/styles/globals.css:87-88, 127-128]().

**Sources:** [packages/ui/src/styles/globals.css:1-227]()

---

## Shared `@onecli/ui` Components and Patterns

The dashboard consumes shared components from the `@onecli/ui` package to maintain visual and functional consistency across monorepo applications:

- **Sidebar Provider**: `SidebarProvider` and `SidebarInset` manage responsive collapsing states and mobile drawer interactions (`useIsMobile`) [apps/web/src/app/(dashboard)/layout.tsx:125-130]().
- **Page Headers**: Standardized text headings are rendered via `PageHeader`, accepting `title` and optional `description` properties [apps/web/src/app/(dashboard)/_components/page-header.tsx:1-13]().
- **Get Started Actions**: The `GetStartedButton` component checks current workspace agent rosters using `useAgents` and conditionally routes users to active chat threads or the agent creation wizard [apps/web/src/app/(dashboard)/_components/get-started-button.tsx:31-95]().

**Sources:** [apps/web/src/app/(dashboard)/layout.tsx:125-152](), [apps/web/src/app/(dashboard)/_components/page-header.tsx:1-13](), [apps/web/src/app/(dashboard)/_components/get-started-button.tsx:31-95]()

---

