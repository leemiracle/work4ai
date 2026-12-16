<!-- source: DeepWiki mcp.deepwiki.com · repo ParadevAI/Paradev · page 6 Other Clients & Shared Packages · fetched 2026-11-16 -->

# Other Clients & Shared Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/components/DashboardSidebarWorkspaceContextMenu/DashboardSidebarWorkspaceContextMenu.test.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/components/DashboardSidebarWorkspaceContextMenu/DashboardSidebarWorkspaceContextMenu.test.tsx)
- [apps/docs/content/docs/cli/cli-reference.mdx](apps/docs/content/docs/cli/cli-reference.mdx)
- [apps/docs/content/docs/sdk/reference.mdx](apps/docs/content/docs/sdk/reference.mdx)
- [packages/cli/src/commands/agents/create/command.test.ts](packages/cli/src/commands/agents/create/command.test.ts)
- [packages/cli/src/commands/agents/create/command.ts](packages/cli/src/commands/agents/create/command.ts)
- [packages/cli/src/commands/terminals/create/command.ts](packages/cli/src/commands/terminals/create/command.ts)
- [packages/cli/src/commands/workspaces/create/command.test.ts](packages/cli/src/commands/workspaces/create/command.test.ts)
- [packages/cli/src/commands/workspaces/create/command.ts](packages/cli/src/commands/workspaces/create/command.ts)
- [packages/cli/src/commands/workspaces/create/createCloudWorkspace.test.ts](packages/cli/src/commands/workspaces/create/createCloudWorkspace.test.ts)
- [packages/cli/src/commands/workspaces/create/createCloudWorkspace.ts](packages/cli/src/commands/workspaces/create/createCloudWorkspace.ts)
- [packages/cli/src/commands/workspaces/get/command.test.ts](packages/cli/src/commands/workspaces/get/command.test.ts)
- [packages/cli/src/commands/workspaces/get/command.ts](packages/cli/src/commands/workspaces/get/command.ts)
- [packages/cli/src/commands/workspaces/list/command.test.ts](packages/cli/src/commands/workspaces/list/command.test.ts)
- [packages/cli/src/commands/workspaces/list/command.ts](packages/cli/src/commands/workspaces/list/command.ts)
- [packages/cli/src/commands/workspaces/open/command.ts](packages/cli/src/commands/workspaces/open/command.ts)
- [packages/cli/src/commands/workspaces/update/command.ts](packages/cli/src/commands/workspaces/update/command.ts)
- [packages/cli/src/commands/workspaces/update/updateCloudWorkspace.test.ts](packages/cli/src/commands/workspaces/update/updateCloudWorkspace.test.ts)
- [packages/cli/src/commands/workspaces/update/updateCloudWorkspace.ts](packages/cli/src/commands/workspaces/update/updateCloudWorkspace.ts)
- [packages/cli/src/lib/open-url.ts](packages/cli/src/lib/open-url.ts)
- [packages/sdk/api.md](packages/sdk/api.md)
- [packages/sdk/src/resources/agents.ts](packages/sdk/src/resources/agents.ts)
- [packages/sdk/src/resources/workspaces.ts](packages/sdk/src/resources/workspaces.ts)
- [packages/shared/package.json](packages/shared/package.json)
- [packages/trpc/src/router/cloud-workspace/cloud-workspace.test.ts](packages/trpc/src/router/cloud-workspace/cloud-workspace.test.ts)

</details>



Paradev provides several supplementary client interfaces and shared packages that support the core desktop application and cloud infrastructure. These include the command-line interface (`packages/cli`), the TypeScript SDK and MCP tooling (`packages/sdk`), a mobile companion application, public web assets and proxy routing (`apps/web`), runtime internationalization (`packages/i18n`), and cross-cutting libraries like the UI kit and shared contracts (`packages/shared`).

Sources:
- `packages/shared/package.json:1-227`

---

## 6.1. CLI & SDK

The CLI (`packages/cli`) and TypeScript SDK (`packages/sdk`) provide programmatic and terminal-based access to Paradev workspaces, tasks, agents, and local host services. The CLI uses a custom runner (`@superset/cli-framework`) to parse arguments, resolve authentication tokens in `~/.paradev/config.json`, and interact with either local host daemons or cloud tRPC procedures.

The SDK (`packages/sdk`) exposes resource-oriented classes such as `Workspaces`, `Tasks`, `Agents`, and `Terminals` that mirror CLI capabilities and report best-effort telemetry events (`sdk_method_called`).

For details, see [CLI & SDK](#6.1).

Sources:
- `apps/docs/content/docs/cli/cli-reference.mdx:1-169`
- `packages/cli/src/commands/workspaces/create/command.ts:1-175`
- `packages/sdk/src/resources/workspaces.ts:1-167`
- `apps/docs/content/docs/sdk/reference.mdx:1-194`

```mermaid
graph TD
    sub5[""CLI and SDK Domain Mapping""]
    CLI["packages/cli"] -->|Resolves Auth Config| AuthConfig["~/.paradev/config.json"]
    CLI -->|Executes Workspace Commands| WorkspacesCommand["packages/cli/src/commands/workspaces/create/command.ts"]
    SDK["packages/sdk"] -->|Resource Client| WorkspacesResource["packages/sdk/src/resources/workspaces.ts"]
    SDK -->|Emits Telemetry| TelemetryEvent["sdk_method_called"]
```
Sources:
- `apps/docs/content/docs/cli/cli-reference.mdx:1-30`
- `packages/cli/src/commands/workspaces/create/command.ts:73-89`
- `packages/sdk/src/resources/workspaces.ts:26-52`

---

## 6.2. Mobile App

The mobile application is built using Expo and provides remote visibility and control over cloud workspaces and mobile agent workflows. It includes native modules written in Swift for high-performance terminal rendering and AI prompt composition, web-based terminal integrations via WebViews, and automated EAS build pipelines.

For details, see [Mobile App](#6.2).

Sources:
- `packages/cli/src/commands/workspaces/open/command.ts:1-68`

```mermaid
graph TD
    sub6[""Mobile App Client Architecture""]
    ExpoMobile["Expo Mobile App"] -->|Routing Structure| ExpoRouter["Expo Router Layouts"]
    ExpoMobile -->|Native Bridge| SwiftComposer["Swift Native Composer Module"]
    ExpoMobile -->|Terminal Runtime| TerminalWebView["Terminal WebView Component"]
```
Sources:
- `packages/cli/src/commands/workspaces/open/command.ts:48-66`

---

## 6.3. Web App & Public Pages

The web application (`apps/web`) handles public-facing views, authentication handoffs from the desktop application, shared page viewers, and proxy routing to backend services. It associates deep links with desktop app launches and renders web previews of workspace contents.

For details, see [Web App & Public Pages](#6.3).

Sources:
- `packages/cli/src/commands/workspaces/open/command.ts:48-59`

---

## 6.4. Internationalization

Paradev utilizes a robust localization pipeline driven by `packages/i18n` using Lingui. It manages locale catalogs, `.po` file compilation, glossaries, runtime language switching, and mobile localization support across web, desktop, and mobile clients.

For details, see [Internationalization](#6.4).

Sources:
- `packages/shared/package.json:1-10`

---

## 6.5. Shared Libraries & UI Kit

Code is extensively shared across applications through dedicated packages in the monorepo:
- `packages/shared`: Contains shared constants, billing definitions (`MACHINE_SIZES`), project configuration parsers, and client contracts [packages/shared/package.json:1-227] [packages/cli/src/commands/workspaces/create/command.ts:1-2].
- `packages/ui`: Houses reusable design system components and specialized AI elements.
- `packages/panes`: Manages layout splits, tabs, and pane registries.
- Email templates and auxiliary formatting utilities.

For details, see [Shared Libraries & UI Kit](#6.5).

Sources:
- `packages/shared/package.json:1-227`
- `packages/cli/src/commands/workspaces/create/command.ts:1-2`

```mermaid
graph TD
    sub7[""Shared Packages Ecosystem Mapping""]
    SharedPkg["packages/shared"] -->|Billing Definitions| MachineSizes["MACHINE_SIZES"]
    SharedPkg -->|Project Parsing| ProjConfigDir["packages/shared/src/project-config/dir.ts"]
    UIPkg["packages/ui"] -->|Design System| AIElements["AI Elements & Components"]
    PanesPkg["packages/panes"] -->|Layout State| MosaicSplit["Mosaic Split Layout Store"]
```
Sources:
- `packages/shared/package.json:1-227`
- `packages/cli/src/commands/workspaces/create/command.ts:1-2`

---

