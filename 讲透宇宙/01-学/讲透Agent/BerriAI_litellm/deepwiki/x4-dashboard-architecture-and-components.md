<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · extra page Dashboard Architecture and Components · fetched 2026-11-13 -->

# Dashboard Architecture and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [litellm/proxy/_experimental/out/404.html](litellm/proxy/_experimental/out/404.html)
- [litellm/proxy/_experimental/out/index.html](litellm/proxy/_experimental/out/index.html)
- [litellm/proxy/_experimental/out/index.txt](litellm/proxy/_experimental/out/index.txt)

</details>



## Purpose and Scope

This document details the technical architecture of the LiteLLM Admin Dashboard, implemented as a Next.js single-page application under `ui/litellm-dashboard/`. Topics covered include the App Router file structure, static export compilation, React component organization, client-side state management, form validation patterns, and layout shell behaviors (including AI Gateway versus Agent Control Plane modes).

---

## Next.js Architecture and Static Export

The dashboard is built with Next.js using the App Router architecture [ui/litellm-dashboard/src/app/(dashboard)/layout.tsx:1](). It is compiled into static assets (`output: "export"`) [ui/litellm-dashboard/next.config.mjs:9]() that are served directly by the LiteLLM FastAPI proxy backend.

### Technology Stack and Build Model

| Technology / Library | Purpose / Role in Codebase | Source |
|----------------------|---------------------------|--------|
| Next.js App Router | Routing framework and static export generation | [ui/litellm-dashboard/next.config.mjs:8-25]() |
| React 18 / Hooks | Component lifecycle, state management, and effects | [ui/litellm-dashboard/src/app/(dashboard)/layout.tsx:1-3]() |
| React Hook Form | Form state management and validation schemas | [ui/litellm-dashboard/src/components/add_model/provider_specific_fields.tsx:9]() |
| TanStack Query | Server state synchronization, caching, and background refetching | [ui/litellm-dashboard/src/components/model_info_view.tsx:3-3]() |
| Tailwind CSS / CVA | Component styling and layout variant management | [ui/litellm-dashboard/src/components/navbar.tsx:17]() |

**Diagram: Build and Serving Lifecycle**

```mermaid
graph TD
    SourceCode["ui/litellm-dashboard/src/"] -->|"npm run build"| NextBuild["Next.js Static Compiler"]
    NextBuild -->|"Generates HTML/JS"| StaticAssets["Static Assets Directory"]
    StaticAssets -->|"Mounted by"| FastAPIProxy["LiteLLM Proxy Server"]
    FastAPIProxy -->|"GET /ui"| BrowserClient["Browser Client"]
    BrowserClient -->|"REST / API calls"| FastAPIProxy
```

Sources: [ui/litellm-dashboard/next.config.mjs:8-25](), [ui/litellm-dashboard/src/app/(dashboard)/layout.tsx:1-20]()

---

## Page Navigation and Layout Shells

The dashboard root layout (`src/app/(dashboard)/layout.tsx`) controls the primary viewport shell. It bifurcates into two distinct operating modes based on the active plugin or gateway context [ui/litellm-dashboard/src/app/(dashboard)/layout.tsx:127-147]().

### View Switching and Modes

1. **AI Gateway Mode**: Mounts the redesigned collapsible sidebar (`SidebarProvider`), `DashboardHeader`, and a vertically scrolling main content pane [ui/litellm-dashboard/src/app/(dashboard)/layout.tsx:108-128]().
2. **Agent Control Plane Mode**: Mounts a full-width `Navbar` and embeds external agent platform user interfaces via `AgentControlPlaneView` using a secure `iframe` [ui/litellm-dashboard/src/app/(dashboard)/layout.tsx:30-103]().

**Diagram: Layout Shell and View Architecture**

```mermaid
graph TD
    RootLayout["src/app/(dashboard)/layout.tsx"] -->|"mode === ai-gateway"| DashboardShell["DashboardShell"]
    RootLayout -->|"mode !== ai-gateway"| AgentMode["AgentControlPlaneView"]
    DashboardShell --> SidebarProvider["SidebarProvider"]
    DashboardShell --> DashboardHeader["DashboardHeader"]
    DashboardShell --> MainScroll["main overflow-y-auto"]
    AgentMode --> PluginIframe["iframe postMessage"]
```

Sources: [ui/litellm-dashboard/src/app/(dashboard)/layout.tsx:30-147](), [ui/litellm-dashboard/src/components/navbar.tsx:34-48]()

---

## Component Structure and Form Subsystems

The dashboard organizes its components around entity management (models, keys, teams, guardrails, and caching). Complex views utilize `react-hook-form` wrapped in provider contexts to maintain form state across collapsible sections.

### Model Creation and Information Management
- **`AddModelForm.tsx`**: Manages model onboarding across providers, handling dynamic field population, credential selection, and connection testing [ui/litellm-dashboard/src/app/(dashboard)/models-and-endpoints/panels/AddModelPanel.tsx]().
- **`ProviderSpecificFields`**: Dynamically renders provider-specific credential inputs and parameter fields fetched via `useProviderFields` [ui/litellm-dashboard/src/components/add_model/provider_specific_fields.tsx:83-166]().
- **`ModelInfoView`**: Renders detailed inspection and editing interfaces for existing model deployments, supporting custom routing configurations and complexity scorers [ui/litellm-dashboard/src/components/model_info_view.tsx:72-140]().

**Diagram: Natural Language to Code Entity Map for Model Workflows**

```mermaid
graph TD
    UserOpensAddModel["Add Model UI Panel"] --> AddModelPanel["src/app/(dashboard)/models-and-endpoints/panels/AddModelPanel.tsx"]
    AddModelPanel --> AddModelForm["src/components/add_model/AddModelForm.tsx"]
    AddModelForm --> ProviderSpecificFields["src/components/add_model/provider_specific_fields.tsx"]
    ProviderSpecificFields --> UseProviderFields["useProviderFields()"]
    AddModelForm --> PrepareRequest["prepareModelAddRequest()"]
    PrepareRequest --> ModelCreateCall["modelCreateCall()"]
    UserInspectsModel["Model Details View"] --> ModelInfoView["src/components/model_info_view.tsx"]
    ModelInfoView --> ModelPatchUpdate["modelPatchUpdateCall()"]
```

Sources: [ui/litellm-dashboard/src/app/(dashboard)/models-and-endpoints/panels/AddModelPanel.tsx](), [ui/litellm-dashboard/src/components/add_model/provider_specific_fields.tsx:83-166](), [ui/litellm-dashboard/src/components/add_model/handle_add_model_submit.tsx:6-30](), [ui/litellm-dashboard/src/components/model_info_view.tsx:72-140]()

---

## Data Flow and Client State Synchronization

Client-side data fetching and caching rely heavily on TanStack Query (`@tanstack/react-query`) combined with custom HTTP client hooks [ui/litellm-dashboard/src/app/(dashboard)/layout.tsx:20-21]().

### Authentication and Session State
- Session tokens stored in cookies are decoded client-side to derive user roles (`userRole`), user identifiers (`userID`), and access privileges [ui/litellm-dashboard/src/components/model_info_view.tsx:66-68]().
- Navigation events in `navbar.tsx` manage worker switches (`handleWorkerSwitch`) by clearing token cookies and updating local storage values (`litellm_selected_worker_id`) before redirecting [ui/litellm-dashboard/src/components/navbar.tsx:53-56]().

**Diagram: Natural Language to Code Entity Map for Navigation and Auth**

```mermaid
graph TD
    UserClicksLogout["User Logout Action"] --> HandleLogout["handleLogout()"]
    HandleLogout --> RevokeSessionAndClearClientState["revokeSessionAndClearClientState()"]
    RevokeSessionAndClearClientState --> RedirectProxy["window.location.href = PROXY_LOGOUT_URL"]
    UserSwitchesWorker["Worker Selector Dropdown"] --> HandleWorkerSwitch["handleWorkerSwitch()"]
    HandleWorkerSwitch --> RevokeSessionAndClearClientState2["revokeSessionAndClearClientState()"]
    RevokeSessionAndClearClientState2 --> RedirectLogin["window.location.href = getLoginUrl()"]
```

Sources: [ui/litellm-dashboard/src/components/navbar.tsx:53-56](), [ui/litellm-dashboard/src/components/model_info_view.tsx:66-68]()

---

## Navigation and Sidebar Structure

The primary navigation is handled by the `Sidebar` component [ui/litellm-dashboard/src/components/leftnav.tsx:24](), which dynamically renders menu items based on user roles and feature flags. The `menuGroups` constant defines the structure of the sidebar [ui/litellm-dashboard/src/components/leftnav.tsx:100]().

### Dynamic Menu Visibility
- `menuItemIsVisible` [ui/litellm-dashboard/src/components/leftnav.tsx:179-190]() determines if a menu item should be displayed based on the `userRole`, `isOrgAdmin`, `isTeamAdmin`, and `enabledPagesInternalUsers` context.
- `adminPageVisibility` [ui/litellm-dashboard/src/components/leftnav.tsx:138-146]() specifically handles visibility for "organizations" and "users" pages.
- `projectPageIsVisible` [ui/litellm-dashboard/src/components/leftnav.tsx:148-156]() controls visibility for the "projects" page based on the `enableProjectsUI` flag and user permissions.
- `pageIsDisabledForInternalUsers` [ui/litellm-dashboard/src/components/leftnav.tsx:158-170]() and `pageIsEnabledForInternalUser` [ui/litellm-dashboard/src/components/leftnav.tsx:172-177]() manage access for internal users to specific pages like "agents" and "vector-stores".

### Collapsible Sidebar
The sidebar can be collapsed or expanded, with its state managed by `sidebarCollapsed` and `onToggleCollapsed` props [ui/litellm-dashboard/src/components/leftnav.tsx:98-99](). The `Navbar` component also provides a toggle button for the sidebar [ui/litellm-dashboard/src/components/navbar.tsx:65-77]().

**Diagram: Sidebar Menu Item Visibility Logic**

```mermaid
graph TD
    MenuItem["MenuItem"] --> Eval["menuItemIsVisible(item, context, isAdmin)"]
    Eval --> AdminCheck{"adminPageVisibility(item, context, isAdmin) != null?"}
    AdminCheck -->|Yes| RetAdmin["Return adminVisibility"]
    AdminCheck -->|No| ProjCheck{"projectPageIsVisible(item, context)?"}
    ProjCheck -->|No| RetFalse["Return false"]
    ProjCheck -->|Yes| AgentCheck{"pageIsDisabledForInternalUsers(item, 'agents', isAdmin, context)?"}
    AgentCheck -->|Yes| RetFalse
    AgentCheck -->|No| VectorCheck{"pageIsDisabledForInternalUsers(item, 'vector-stores', isAdmin, context)?"}
    VectorCheck -->|Yes| RetFalse
    VectorCheck -->|No| RoleCheck{"item.roles && !item.roles.includes(context.userRole)?"}
    RoleCheck -->|Yes| RetFalse
    RoleCheck -->|No| InternalCheck{"(!isAdmin && context.enabledPagesInternalUsers != null)?"}
    InternalCheck -->|Yes| RetInternal["Return pageIsEnabledForInternalUser(item, context)"]
    InternalCheck -->|No| RetTrue["Return true"]
```

Sources: [ui/litellm-dashboard/src/components/leftnav.tsx:108-199](), [ui/litellm-dashboard/src/components/navbar.tsx:65-77]()

---

## Component and Lint Conventions

The dashboard adheres to specific component and linting conventions to maintain code quality and consistency.

### Naming Conventions
- Components are generally named using PascalCase, as seen in `AdminPanel.tsx` [ui/litellm-dashboard/eslint-suppressions.json:7](), `add_agent_form.tsx` [ui/litellm-dashboard/eslint-suppressions.json:12](), and `budget_modal.tsx` [ui/litellm-dashboard/eslint-suppressions.json:76]().
- Filenames for components are also expected to be in PascalCase, enforced by the `local/filename-pascal-case` lint rule [ui/litellm-dashboard/eslint-suppressions.json:14]().

### Linting Rules and Budgets
The project uses ESLint with custom rules and budget configurations to manage code complexity and maintainability.
- `eslint-budgets.json` [ui/litellm-dashboard/eslint-budgets.json:1-11]() defines maximum allowed counts for various linting issues, such as `no-console`, `complexity`, `max-depth`, and custom rules like `local/no-large-inline-object-arg`.
- `eslint-suppressions.json` [ui/litellm-dashboard/eslint-suppressions.json:1-245]() lists specific files and the linting rules they are allowed to suppress, along with a count of suppressions. This helps track and manage technical debt. For example, `no-nested-ternary` is suppressed in `add_agent_form.tsx` [ui/litellm-dashboard/eslint-suppressions.json:19-21]().
- `scripts/check-lint-budgets.mjs` is used to enforce these budgets during CI/CD [ui/litellm-dashboard/eslint-suppressions.json:3-5]().

Sources: [ui/litellm-dashboard/eslint-budgets.json:1-11](), [ui/litellm-dashboard/eslint-suppressions.json:1-245]()

---

