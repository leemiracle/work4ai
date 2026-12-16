<!-- source: DeepWiki mcp.deepwiki.com · repo midday-ai/midday · extra page Navigation and Layout · fetched 2026-11-17 -->

# Navigation and Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/scripts/cancel-all-polar-subscriptions.ts](apps/api/scripts/cancel-all-polar-subscriptions.ts)
- [apps/api/src/rest/routers/webhooks/polar/index.ts](apps/api/src/rest/routers/webhooks/polar/index.ts)
- [apps/api/src/trpc/routers/billing.ts](apps/api/src/trpc/routers/billing.ts)
- [apps/dashboard/public/assets/setup-animation-dark.json](apps/dashboard/public/assets/setup-animation-dark.json)
- [apps/dashboard/src/actions/revalidate-action.ts](apps/dashboard/src/actions/revalidate-action.ts)
- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx)
- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/settings/billing/page.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/settings/billing/page.tsx)
- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/upgrade/page.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/upgrade/page.tsx)
- [apps/dashboard/src/components/app-sunset-banner.tsx](apps/dashboard/src/components/app-sunset-banner.tsx)
- [apps/dashboard/src/components/delete-account.tsx](apps/dashboard/src/components/delete-account.tsx)
- [apps/dashboard/src/components/delete-team.tsx](apps/dashboard/src/components/delete-team.tsx)
- [apps/dashboard/src/components/display-name.tsx](apps/dashboard/src/components/display-name.tsx)
- [apps/dashboard/src/components/loading-transactions-event.tsx](apps/dashboard/src/components/loading-transactions-event.tsx)
- [apps/dashboard/src/components/main-menu.tsx](apps/dashboard/src/components/main-menu.tsx)
- [apps/dashboard/src/components/manage-subscription.tsx](apps/dashboard/src/components/manage-subscription.tsx)
- [apps/dashboard/src/components/secondary-menu.tsx](apps/dashboard/src/components/secondary-menu.tsx)
- [apps/dashboard/src/components/sidebar.tsx](apps/dashboard/src/components/sidebar.tsx)
- [apps/dashboard/src/components/tables/select-team/table.tsx](apps/dashboard/src/components/tables/select-team/table.tsx)
- [apps/dashboard/src/components/tables/teams/table.tsx](apps/dashboard/src/components/tables/teams/table.tsx)
- [apps/dashboard/src/components/team-dropdown.tsx](apps/dashboard/src/components/team-dropdown.tsx)
- [apps/dashboard/src/components/team-members.tsx](apps/dashboard/src/components/team-members.tsx)
- [apps/dashboard/src/components/user-menu.tsx](apps/dashboard/src/components/user-menu.tsx)
- [apps/website/src/app/updates/posts/joining-ramp.mdx](apps/website/src/app/updates/posts/joining-ramp.mdx)
- [docs/subscription-cancellation-flow.md](docs/subscription-cancellation-flow.md)
- [packages/db/src/queries/users.ts](packages/db/src/queries/users.ts)
- [packages/ui/src/components/icons.tsx](packages/ui/src/components/icons.tsx)

</details>



This page documents the application shell components for the Midday dashboard: the `Sidebar`, `MainMenu`, `UserMenu`, `TeamDropdown`, `SecondaryMenu`, and the `Icons` registry that serves them all. These components together form the persistent frame around every authenticated page.

For information on authentication and route protection, see [3.1 Authentication and Session Management]().

---

## Application Shell Overview

The dashboard layout is defined in `apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx`. It provides a structured environment for authenticated users, including data prefetching and onboarding enforcement.

### Layout Composition
The layout consists of several persistent regions:
- **Sidebar**: Left-aligned navigation containing the logo, `MainMenu`, and `TeamDropdown` [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx:48]().
- **Header**: Top-aligned bar containing the search trigger, notifications, and `UserMenu` [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx:52]().
- **Content Area**: Centered content region with responsive padding (`px-4 md:px-8`) [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx:53-54]().
- **Global Providers**: Includes `GlobalSheetsProvider`, `GlobalTimerProvider`, and `ExportStatus` tracking [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx:56-58]().

### Data Prefetching and Guards
Before rendering, the layout performs a `batchPrefetch` for current team data, invoice settings, and global search options [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx:24-28](). It also enforces authentication and onboarding status; if a user lacks a `fullName` or `teamId`, they are redirected to the onboarding flow [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx:41-43]().

**Component Composition Diagram**

```mermaid
graph TD
  Layout["Layout (sidebar/layout.tsx)"]
  Sidebar["Sidebar (sidebar.tsx)"]
  Header["Header (header.tsx)"]
  MainMenu["MainMenu (main-menu.tsx)"]
  TeamDropdown["TeamDropdown (team-dropdown.tsx)"]
  UserMenu["UserMenu (user-menu.tsx)"]
  GlobalSheets["GlobalSheetsProvider"]
  ExportStatus["ExportStatus"]
  
  Layout --> Sidebar
  Layout --> Header
  Layout --> GlobalSheets
  Layout --> ExportStatus
  
  Sidebar --> MainMenu
  Sidebar --> TeamDropdown
  Header --> UserMenu
  Layout --> PageContent["Page Content (children)"]
```

Sources: [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx:16-63](), [apps/dashboard/src/components/sidebar.tsx:26-59]()

---

## Sidebar

The `Sidebar` is a client component that manages its own expand/collapse state.

### Expand / Collapse Behavior
The sidebar expands and collapses via hover events (`onMouseEnter` and `onMouseLeave`) [apps/dashboard/src/components/sidebar.tsx:36-37](). Width transitions between `w-[70px]` (collapsed) and `w-[240px]` (expanded) using a `cubic-bezier` ease over 200ms [apps/dashboard/src/components/sidebar.tsx:32-34](). The `isExpanded` state is passed down to `MainMenu` and `TeamDropdown` so they can adjust their visual density.

**State and Layout Diagram**

```mermaid
stateDiagram-v2
  [*] --> Collapsed: default
  Collapsed --> Expanded: onMouseEnter
  Expanded --> Collapsed: onMouseLeave

  state Collapsed {
    width: "70px"
    label: "Icons only"
  }
  state Expanded {
    width: "240px"
    label: "Icons + Labels + Chevrons"
  }
```

Sources: [apps/dashboard/src/components/sidebar.tsx:27-59](), [apps/dashboard/src/components/main-menu.tsx:202-216]()

---

## MainMenu

The `MainMenu` component handles the primary navigation links. It uses a defined list of `items` mapping paths to names and optional child routes [apps/dashboard/src/components/main-menu.tsx:22-97]().

### Navigation Structure
| Path | Name | Icon | Sub-navigation (Children) |
|---|---|---|---|
| `/` | Overview | `Icons.Overview` | — |
| `/reports` | Reports | `Icons.Monitoring` | — |
| `/transactions` | Transactions | `Icons.Transactions` | Categories, Connect bank, Import, Create new |
| `/inbox` | Inbox | `Icons.Inbox2` | Settings |
| `/invoices` | Invoices | `Icons.Invoice` | Products, Create new |
| `/tracker` | Tracker | `Icons.Tracker` | Create new |
| `/customers` | Customers | `Icons.Customers` | Create new |
| `/vault` | Vault | `Icons.Vault` | — |
| `/apps` | Apps | `Icons.Apps` | All, Installed |
| `/settings` | Settings | `Icons.Settings` | General, Billing, Bank Connections, Members, Notifications, Developer |

### Item Expansion and Staggering
Sub-navigation items (rendered via `ChildItem`) are only visible when the sidebar is expanded and the specific parent item is toggled [apps/dashboard/src/components/main-menu.tsx:182](). Child items animate in with a staggered `transitionDelay` based on their index to create a smooth entrance effect [apps/dashboard/src/components/main-menu.tsx:148-151]().

Sources: [apps/dashboard/src/components/main-menu.tsx:9-97](), [apps/dashboard/src/components/main-menu.tsx:112-167]()

---

## Icons Registry

The icon system is centralized in `packages/ui/src/components/icons.tsx`. It provides a consistent `SVGIcon` wrapper that handles standard properties like `size`, `stroke`, and `viewBox` [packages/ui/src/components/icons.tsx:124-152]().

### Icon Mapping
The registry uses a mix of custom SVGs (like the Midday Logo) and icons from `react-icons/md` (Material Design) [packages/ui/src/components/icons.tsx:4-109]().

**Natural Language to Code Entity (Icons)**
| Concept | Code Entity (`Icons` key) | Source Entity |
|---|---|---|
| Platform Logo | `Icons.Logo` | Custom Path [packages/ui/src/components/icons.tsx:163-173]() |
| Small Logo | `Icons.LogoSmall` | Custom Path [packages/ui/src/components/icons.tsx:155-162]() |
| Account Balance | `MdOutlineAccountBalance` | `react-icons/md` [packages/ui/src/components/icons.tsx:30]() |
| Pie Chart | `MdOutlinePieChart` | `react-icons/md` [packages/ui/src/components/icons.tsx:76]() |
| GitHub | `FiGithub` | `react-icons/fi` [packages/ui/src/components/icons.tsx:2]() |

Sources: [packages/ui/src/components/icons.tsx:154-173](), [apps/dashboard/src/components/main-menu.tsx:9-20]()

---

## TeamDropdown

Located at the bottom of the sidebar, the `TeamDropdown` allows users to switch between different team contexts.

### Data and Switching Logic
- **Current User**: Fetched via `useUserQuery` [apps/dashboard/src/components/team-dropdown.tsx:45]().
- **Team List**: Fetched via `trpc.team.list` [apps/dashboard/src/components/team-dropdown.tsx:66-68]().
- **Switching**: Triggered by `changeTeamMutation` using `trpc.user.switchTeam` [apps/dashboard/src/components/team-dropdown.tsx:56-64]().
- **Revalidation**: After a team switch, `revalidateAfterTeamChange` (server action) is called to refresh the UI and clear stale data [apps/dashboard/src/components/team-dropdown.tsx:61]().

### Visual Feedback
The component uses `framer-motion` to animate the stack of team avatars. When `isActive` is true, the avatars expand vertically into a selectable list [apps/dashboard/src/components/team-dropdown.tsx:120-165](). It also includes an "Add" button to navigate to `/onboarding` for creating new teams [apps/dashboard/src/components/team-dropdown.tsx:133-142]().

Sources: [apps/dashboard/src/components/team-dropdown.tsx:43-112](), [apps/dashboard/src/actions/revalidate-action.ts]()

---

## UserMenu

The `UserMenu` provides access to personal account settings and global application features.

### Features and Integrations
- **Account Links**: Links to `/account`, `/account/support`, and `/account/teams` [apps/dashboard/src/components/user-menu.tsx:72-83]().
- **App Store Integration**: Displays logos for connected Model Context Protocol (MCP) apps (ChatGPT, Claude, Gemini, Cursor) [apps/dashboard/src/components/user-menu.tsx:88-113]().
- **Desktop Client**: Includes a link to download the Mac app if the user is currently in a web browser, detected via `isDesktopApp()` [apps/dashboard/src/components/user-menu.tsx:115-135]().
- **Theme Switching**: Integrates the `ThemeSwitch` component for light/dark mode toggling [apps/dashboard/src/components/user-menu.tsx:140]().

**UserMenu Data Flow**

```mermaid
flowchart LR
  UserQuery["useUserQuery (hook)"] --> UserMenu["UserMenu Component"]
  UserMenu --> Avatar["Avatar (AvatarImageNext)"]
  UserMenu --> SignOut["SignOut Component"]
  UserMenu --> ThemeSwitch["ThemeSwitch Component"]
  
  subgraph DataEntities ["Code Entities"]
    UserQuery -- "fullName, email, avatarUrl" --> UserMenu
  end
```

Sources: [apps/dashboard/src/components/user-menu.tsx:30-155](), [apps/dashboard/src/hooks/use-user.ts]()

---

## SecondaryMenu

The `SecondaryMenu` component provides horizontal sub-navigation within specific dashboard sections (e.g., Settings or Invoices). It takes an array of `items` containing `path` and `label` [apps/dashboard/src/components/secondary-menu.tsx:7-14](). It highlights the active link by comparing the `pathname` from `usePathname()` with the item's path [apps/dashboard/src/components/secondary-menu.tsx:29-31]().

Sources: [apps/dashboard/src/components/secondary-menu.tsx:16-39]()

---

