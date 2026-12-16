<!-- source: DeepWiki mcp.deepwiki.com · repo anomalyco/opencode · extra page Settings & Preferences · fetched 2026-11-19 -->

# Settings & Preferences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/app/e2e/regression/mcp-workspace-toggle.spec.ts](packages/app/e2e/regression/mcp-workspace-toggle.spec.ts)
- [packages/app/e2e/regression/mobile-model-pickers.spec.ts](packages/app/e2e/regression/mobile-model-pickers.spec.ts)
- [packages/app/e2e/regression/session-summary.spec.ts](packages/app/e2e/regression/session-summary.spec.ts)
- [packages/app/e2e/regression/settings-search.spec.ts](packages/app/e2e/regression/settings-search.spec.ts)
- [packages/app/e2e/utils/console.ts](packages/app/e2e/utils/console.ts)
- [packages/app/src/providers/connect/chatgpt-usage-limit.stories.tsx](packages/app/src/providers/connect/chatgpt-usage-limit.stories.tsx)
- [packages/app/src/providers/connect/chatgpt-usage-limit.tsx](packages/app/src/providers/connect/chatgpt-usage-limit.tsx)
- [packages/app/src/providers/connect/chatgpt-welcome.stories.tsx](packages/app/src/providers/connect/chatgpt-welcome.stories.tsx)
- [packages/app/src/providers/connect/chatgpt-welcome.tsx](packages/app/src/providers/connect/chatgpt-welcome.tsx)
- [packages/app/src/providers/connect/controller.ts](packages/app/src/providers/connect/controller.ts)
- [packages/app/src/providers/connect/dialog.tsx](packages/app/src/providers/connect/dialog.tsx)
- [packages/app/src/providers/connect/form-machine.test.ts](packages/app/src/providers/connect/form-machine.test.ts)
- [packages/app/src/providers/connect/form-machine.ts](packages/app/src/providers/connect/form-machine.ts)
- [packages/app/src/providers/connect/machine.test.ts](packages/app/src/providers/connect/machine.test.ts)
- [packages/app/src/providers/connect/machine.ts](packages/app/src/providers/connect/machine.ts)
- [packages/app/src/providers/connect/mcp-dialog.tsx](packages/app/src/providers/connect/mcp-dialog.tsx)
- [packages/app/src/providers/connect/mcp-sign-in.tsx](packages/app/src/providers/connect/mcp-sign-in.tsx)
- [packages/app/src/providers/connect/mcp.tsx](packages/app/src/providers/connect/mcp.tsx)
- [packages/app/src/providers/models/manage.css](packages/app/src/providers/models/manage.css)
- [packages/app/src/providers/models/manage.tsx](packages/app/src/providers/models/manage.tsx)
- [packages/app/src/providers/models/select-dialog.css](packages/app/src/providers/models/select-dialog.css)
- [packages/app/src/providers/models/select-dialog.tsx](packages/app/src/providers/models/select-dialog.tsx)
- [packages/app/src/runtime/server/global-sync/utils.test.ts](packages/app/src/runtime/server/global-sync/utils.test.ts)
- [packages/app/src/runtime/server/global-sync/utils.ts](packages/app/src/runtime/server/global-sync/utils.ts)
- [packages/app/src/servers/registry/controller.ts](packages/app/src/servers/registry/controller.ts)
- [packages/app/src/servers/registry/row-menu.tsx](packages/app/src/servers/registry/row-menu.tsx)
- [packages/app/src/session/commands/fork-dialog.tsx](packages/app/src/session/commands/fork-dialog.tsx)
- [packages/app/src/session/composer/free-limit-panel.tsx](packages/app/src/session/composer/free-limit-panel.tsx)
- [packages/app/src/session/composer/go-limit-tray.tsx](packages/app/src/session/composer/go-limit-tray.tsx)
- [packages/app/src/session/fork.ts](packages/app/src/session/fork.ts)
- [packages/app/src/session/usage-exceeded-dialogs.test.ts](packages/app/src/session/usage-exceeded-dialogs.test.ts)
- [packages/app/src/session/usage-exceeded-dialogs.tsx](packages/app/src/session/usage-exceeded-dialogs.tsx)
- [packages/app/src/settings/models/models.tsx](packages/app/src/settings/models/models.tsx)
- [packages/app/src/settings/navigation.tsx](packages/app/src/settings/navigation.tsx)
- [packages/app/src/settings/palette.ts](packages/app/src/settings/palette.ts)
- [packages/app/src/settings/providers/account-actions.ts](packages/app/src/settings/providers/account-actions.ts)
- [packages/app/src/settings/providers/console-extensions.test.ts](packages/app/src/settings/providers/console-extensions.test.ts)
- [packages/app/src/settings/providers/console-extensions.ts](packages/app/src/settings/providers/console-extensions.ts)
- [packages/app/src/settings/providers/console-link.tsx](packages/app/src/settings/providers/console-link.tsx)
- [packages/app/src/settings/providers/extensions.tsx](packages/app/src/settings/providers/extensions.tsx)
- [packages/app/src/settings/providers/providers.tsx](packages/app/src/settings/providers/providers.tsx)
- [packages/app/src/settings/route.test.ts](packages/app/src/settings/route.test.ts)
- [packages/app/src/settings/route.ts](packages/app/src/settings/route.ts)
- [packages/app/src/settings/search-empty.tsx](packages/app/src/settings/search-empty.tsx)
- [packages/app/src/settings/search-machine.test.ts](packages/app/src/settings/search-machine.test.ts)
- [packages/app/src/settings/search-machine.ts](packages/app/src/settings/search-machine.ts)
- [packages/app/src/settings/search-reveal.ts](packages/app/src/settings/search-reveal.ts)
- [packages/app/src/settings/search.css](packages/app/src/settings/search.css)
- [packages/app/src/settings/search.tsx](packages/app/src/settings/search.tsx)
- [packages/app/src/settings/servers/inventory.test.ts](packages/app/src/settings/servers/inventory.test.ts)
- [packages/app/src/settings/servers/inventory.ts](packages/app/src/settings/servers/inventory.ts)
- [packages/app/src/settings/servers/machine.test.ts](packages/app/src/settings/servers/machine.test.ts)
- [packages/app/src/settings/servers/machine.ts](packages/app/src/settings/servers/machine.ts)
- [packages/app/src/settings/servers/servers.tsx](packages/app/src/settings/servers/servers.tsx)
- [packages/app/src/settings/servers/switcher.tsx](packages/app/src/settings/servers/switcher.tsx)
- [packages/app/src/settings/servers/unavailable.tsx](packages/app/src/settings/servers/unavailable.tsx)
- [packages/app/src/settings/settings.css](packages/app/src/settings/settings.css)
- [packages/app/src/settings/shell.tsx](packages/app/src/settings/shell.tsx)
- [packages/app/src/settings/surface.tsx](packages/app/src/settings/surface.tsx)
- [packages/app/src/settings/workspaces/project-extensions.tsx](packages/app/src/settings/workspaces/project-extensions.tsx)
- [packages/app/src/settings/workspaces/project-model.ts](packages/app/src/settings/workspaces/project-model.ts)
- [packages/app/src/settings/workspaces/project.css](packages/app/src/settings/workspaces/project.css)
- [packages/app/src/settings/workspaces/project.tsx](packages/app/src/settings/workspaces/project.tsx)
- [packages/app/src/settings/workspaces/projects.tsx](packages/app/src/settings/workspaces/projects.tsx)
- [packages/app/src/shell/layout/project-icon.tsx](packages/app/src/shell/layout/project-icon.tsx)
- [packages/app/src/shell/search-list.css](packages/app/src/shell/search-list.css)
- [packages/app/src/shell/titlebar/history.ts](packages/app/src/shell/titlebar/history.ts)
- [packages/app/test-browser/provider-catalog.test.ts](packages/app/test-browser/provider-catalog.test.ts)
- [packages/gui-plugins/src/details/i18n/en.ts](packages/gui-plugins/src/details/i18n/en.ts)
- [packages/gui-plugins/src/details/popover-machine.test.ts](packages/gui-plugins/src/details/popover-machine.test.ts)
- [packages/gui-plugins/src/details/popover-machine.ts](packages/gui-plugins/src/details/popover-machine.ts)
- [packages/gui-plugins/src/details/popover.tsx](packages/gui-plugins/src/details/popover.tsx)
- [packages/gui-plugins/src/details/server-panel.tsx](packages/gui-plugins/src/details/server-panel.tsx)
- [packages/gui-plugins/src/details/service-load-machine.test.ts](packages/gui-plugins/src/details/service-load-machine.test.ts)
- [packages/gui-plugins/src/details/service-load-machine.ts](packages/gui-plugins/src/details/service-load-machine.ts)
- [packages/gui-plugins/src/microsoft-office/slide-fonts-machine.test.ts](packages/gui-plugins/src/microsoft-office/slide-fonts-machine.test.ts)
- [packages/gui-plugins/src/microsoft-office/slide-fonts-machine.ts](packages/gui-plugins/src/microsoft-office/slide-fonts-machine.ts)
- [packages/gui-plugins/src/microsoft-office/slide-fonts.ts](packages/gui-plugins/src/microsoft-office/slide-fonts.ts)
- [packages/tui/src/component/usage.tsx](packages/tui/src/component/usage.tsx)
- [packages/tui/src/util/usage-limits.ts](packages/tui/src/util/usage-limits.ts)
- [packages/tui/test/util/usage-limits.test.ts](packages/tui/test/util/usage-limits.test.ts)
- [packages/ui/src/icons/icon/additional-icons.ts](packages/ui/src/icons/icon/additional-icons.ts)
- [packages/ui/src/icons/new-icons.ts](packages/ui/src/icons/new-icons.ts)

</details>



## Purpose and Scope

This page documents the detailed implementation of the OpenCode app's settings and preferences surfaces, located primarily under `packages/app/src/settings/` [packages/app/src/settings/settings.css:1-279](). It covers the architecture and data flow of general application settings, models and provider connections, keybinds, shell integration, workspace and project inventories, servers inventory, MCP and extension toggles, experimental feature flags, and the search system incorporated into settings. This page serves as a comprehensive technical reference for developers contributing to settings-related code.

---

## 1. Settings Surface & View Routing Architecture

The settings system is centralized around the `SettingsSurfaceProvider` context (defined in `packages/app/src/settings/surface.tsx`), which manages synchronization between the application settings view and the router's location state. This provider parses URL parameters to determine the active settings scope and subpage, dispatching navigation updates accordingly.

The settings UI supports three primary scope levels:
- **Root level:** Global app preferences such as appearance, general settings, notifications, and shortcuts [packages/app/src/settings/shell.tsx:39-44]().
- **Server level:** Settings scoped to a server connection including servers inventory, providers, models, extensions, workspaces, and projects [packages/app/src/settings/shell.tsx:46-51]().
- **Project level:** Nested settings scoped within a project under a specific server, including general project options and extensions [packages/app/src/settings/shell.tsx:69-73]().

The system implements navigation guards and redirects to handle asynchronous server discovery and disconnection events gracefully via `settingsViewRedirect` [packages/app/src/settings/shell.tsx:130-137]().

```mermaid
graph TD
    A["SettingsSurfaceProvider"] --> B["useLocation"]
    A --> C["parseSettingsView"]
    C --> D["SettingsRootTab"]
    C --> E["SettingsServerTab"]
    C --> F["SettingsProjectTab"]
    B --> G["SettingsScreen"]
    G --> H["SettingsGeneral"]
    G --> I["SettingsModels"]
    G --> J["SettingsProjects"]
    G --> K["SettingsKeybinds"]

    subgraph "Code Entities"
    A
    C
    G
    end

    subgraph "Natural Language Concepts"
    D
    E
    F
    end
```
*Diagram: Settings Navigation and View Routing Architecture bridging runtime service providers to UI screen components.*

Sources: `packages/app/src/settings/surface.tsx()`, `packages/app/src/settings/shell.tsx:39-137()`

---

## 2. Servers & Workspaces Inventory Management

The settings inventory subsystem manages the enumeration and state of active servers and their projects/workspaces.

- **Servers inventory** is coordinated via `useSettingsServers` and the loaded state in `packages/app/src/settings/servers/inventory.ts` [packages/app/src/settings/shell.tsx:22](). This includes servers added directly or through external extensions (SSH, WSL, etc.).
- **Projects inventory** is obtained from the server context (`useServerCtx`), combining tracked "live" projects and synced project metadata. Deduplication prevents redundant display and avoids reactive allocations that cause unwanted eviction/reload loops.
- **`SettingsProjects`** component provides the project list UI, with support for filtering by name, directory picking, and multi-addition of projects to server context [packages/app/src/settings/shell.tsx:26]().

```mermaid
graph TD
    A["useSettingsServers"] --> C["useSettingsServersLoaded"]
    B["serverPagesConnection"] --> C
    C --> D["SettingsServerList"]
    E["useGlobal"] --> F["ServerConnection.Any"]
    F --> G["SettingsProjects"]
    G --> H["SettingsProjectGeneral"]

    subgraph "Code Entities"
    A
    C
    E
    F
    G
    end

    subgraph "Natural Language Concepts"
    D
    H
    end
```
*Diagram: Server and Project Inventory resolution and data flow.*

Sources: `packages/app/src/settings/shell.tsx:22-26()`

---

## 3. Models & Provider Connections

The models settings panel and provider integrations are managed via `SettingsModels` [packages/app/src/settings/shell.tsx:18]() and `SettingsProviders` [packages/app/src/settings/shell.tsx:17]().

- Uses Effect Schema to persist and validate model-related preferences, such as collapsed state per server scope, via the persistence mechanism [packages/app/src/providers/connect/dialog.tsx:83-87]().
- Manages filtered lists of models, grouping, and provider metadata (`useProviders`, `useIntegrations`) [packages/app/src/providers/connect/controller.ts:50-51]().
- Model visibility toggling updates the centralized models service reactively through state mutations [packages/app/src/providers/models/select-dialog.tsx:110-154]().
- Provides programmatic focus and scrolling behavior for model provider sections when navigated within the UI [packages/app/src/providers/models/select-dialog.tsx:169-178]().

```mermaid
graph TD
    A["useProviders"] --> B["useIntegrations"]
    B --> C["SettingsProviders"]
    C --> D["DialogConnectProvider"]
    D --> E["createProviderDialogController"]
    E --> F["SettingsModels"]

    subgraph "Code Entities"
    A
    B
    C
    D
    E
    F
    end

    subgraph "Natural Language Concepts"
    D
    F
    end
```
*Diagram: Model configuration persistence and provider grouping logic.*

Sources: `packages/app/src/settings/shell.tsx:17-18()`, `packages/app/src/providers/connect/controller.ts:31-40()`, `packages/app/src/providers/models/select-dialog.tsx:110-178()`

---

## 4. Keybinds Configuration & Recorder

The keybinds settings module manages keyboard shortcut mappings and recording:
- Defines logical grouping of keybinds into groups such as General, Session, Navigation, Model and Agent, Terminal, and Prompt.
- Keyboard event recording filters only non-modifier keys and composes normalized strings reflecting platform modifier conventions [packages/app/e2e/regression/session-summary.spec.ts:30-34]().
- Generates grouped and filtered views for display in the UI and synchronizes with local persistence storage [packages/app/e2e/regression/session-summary.spec.ts:56-57]().

```mermaid
graph TD
    A["parseKeybind"] --> B["formatKeybindParts"]
    B --> C["matchKeybinds"]
    C --> D["SettingsKeybinds"]

    subgraph "Code Entities"
    A
    B
    C
    D
    end

    subgraph "Natural Language Concepts"
    D
    end
```
*Diagram: Keybind recording and filtered catalog generation pipeline.*

Sources: `packages/app/src/providers/models/select-dialog.tsx:56()`, `packages/app/e2e/regression/session-summary.spec.ts:30-63()`

---

## 5. Shell Configuration

The shell configuration is managed through general settings components, allowing users to select their preferred shell from a list of available shells.
- Generates options for the select component, including an "auto" default and distinguishing terminal-only shells.
- Shell settings can be configured globally or per project, integrating with terminal execution layers and the process daemon [packages/app/src/settings/shell.tsx:12]().

Sources: `packages/app/src/settings/shell.tsx:12()`

---

## 6. Workspaces/Projects Configuration

The settings for workspaces and projects are handled by `SettingsWorkspaces` [packages/app/src/settings/shell.tsx:24]() and `SettingsProjects` [packages/app/src/settings/shell.tsx:26]().
- **`SettingsWorkspaces`** manages destinations and tracks recently used workspaces.
- **`SettingsProjects`** lists projects associated with the current server, allowing users to manage them. It supports adding new projects and viewing project-specific settings.
- Project-specific settings are accessed via `SettingsProjectGeneral` [packages/app/src/settings/shell.tsx:31]() and `ProjectSettingsExtensions` [packages/app/src/settings/shell.tsx:32](), which are nested within the project view.

Sources: `packages/app/src/settings/shell.tsx:24-32()`

---

## 7. MCP & Extensions Toggles

The extensions tab (`SettingsExtensions`) manages Model Context Protocol (MCP) servers, plugins, and skills [packages/app/src/settings/providers/extensions.tsx:33-36]() :
- **MCP Servers:** Synchronizes server connection states (`data.location.mcp.server.sync`) across default and project-specific locations [packages/app/src/settings/providers/extensions.tsx:50-55](). Allows enabling, disabling, and reconnecting MCP servers [packages/app/src/settings/providers/extensions.tsx:65-66]().
- **Plugins:** Lists and manages extension plugins via `serverSdk.api.plugin.list` with event subscription listeners for `plugin.updated` [packages/app/src/settings/providers/extensions.tsx:70-78]().
- **Skills:** Synchronizes and lists available skills per location [packages/app/src/settings/providers/extensions.tsx:90-94]().

```mermaid
graph TD
    A["SettingsExtensions"] --> B["useMcpController"]
    B --> C["data.location.mcp.server.sync"]
    C --> D["McpServer List"]
    A --> E["serverSdk.api.plugin.list"]
    E --> F["Plugin List"]
    A --> G["data.location.skill.sync"]
    G --> H["Skill List"]

    subgraph "Code Entities"
    A
    B
    C
    E
    G
    end

    subgraph "Natural Language Concepts"
    D
    F
    H
    end
```
*Diagram: Extensions, MCP, and Skills synchronization and management pipeline.*

Sources: `packages/app/src/settings/providers/extensions.tsx:33-94()`

---

## 8. Experimental Flags

Experimental features are managed in the `SettingsExperimental` component [packages/app/src/settings/shell.tsx:14]().
- The `experimentalSettingsAvailable` flag/function determines if any experimental settings are available to be displayed.
- These settings control the visibility of new UI designs, experimental MCP capabilities, and feature toggles.

Sources: `packages/app/src/settings/shell.tsx:14()`

---

## 9. Settings Search Engine & Empty States

The settings search supports rapid filtering of settings sections, items, and commands:
- Employs `ResizeObserver` and CSS keyframe animations to measure overflow and dynamically apply CSS mask gradients serving as fade indicators on input and scroll containers [packages/app/src/settings/settings.css:93-147]().
- Integrated into settings to filter numerous sections and provide accessible fallback messaging on empty search results [packages/app/src/shell/search-list.css:107-116]().
- The `surface.search` controller manages input focus, keyboard navigation, and result highlighting within the settings screen [packages/app/src/settings/shell.tsx:83-101]().

```mermaid
graph TD
    A["SettingsScreen"] --> B["surface.search.attach"]
    B --> C["ResizeObserver"]
    C --> D["CSS Mask Gradients"]
    A --> E["search.expanded"]
    E --> F["HTMLInputElement"]

    subgraph "Code Entities"
    A
    B
    E
    F
    end

    subgraph "Natural Language Concepts"
    C
    D
    end
```
*Diagram: Search catalog integration and measurement pipeline.*

Sources: `packages/app/src/settings/settings.css:93-147()`, `packages/app/src/shell/search-list.css:107-116()`, `packages/app/src/settings/shell.tsx:83-101()`

---

## 10. Styling, Container Queries & Layout

The settings UI layout is styled with scoped CSS and utility classes, leveraging CSS container queries for responsive and complex layouts [packages/app/src/settings/settings.css:1-279]().
- Core styles reside in `packages/app/src/settings/settings.css`.
- Settings screens implement a layout with a fixed 328px sidebar for navigation tabs and a flexible content panel capped at 720px width [packages/app/src/settings/settings.css:39-60]().
- Applies shell inset variables (`--shell-inline-inset`, `--shell-top-inset`, `--shell-bottom-inset`) to position the settings screen precisely within the desktop and web app shells [packages/app/src/settings/settings.css:11-15]().

Sources: `packages/app/src/settings/settings.css:1-279()`

---

## Summary Table of Key Components

| Settings Surface         | Description                                           | Primary Location                          |
|-------------------------|-------------------------------------------------------|-------------------------------------------|
| `SettingsSurfaceProvider` | Root context provider syncing settings view with router | `packages/app/src/settings/surface.tsx`   |
| Servers Inventory       | Managing active servers including extensions            | `packages/app/src/settings/servers/inventory.ts` |
| Projects Inventory      | Projects tracked per server, with filtering & adding UI | `packages/app/src/settings/workspaces/projects.tsx` |
| Models Panel            | Model visibility, provider grouping, persisted state    | `packages/app/src/settings/models/models.tsx` |
| Keybinds Manager        | Keyboard shortcut mapping, recording, fuzzy search     | `packages/app/src/settings/keybinds/keybinds.tsx` |
| Shell Configuration     | Selecting and managing the default shell               | `packages/app/src/settings/general/general.tsx` |
| Workspaces/Projects     | Managing workspace destinations and project settings   | `packages/app/src/settings/workspaces/workspaces.tsx` |
| MCP & Extensions        | Managing MCP servers, plugins, and skills              | `packages/app/src/settings/providers/extensions.tsx` |
| Experimental Flags      | Toggling experimental features                         | `packages/app/src/settings/experimental/experimental.tsx` |
| Settings Search         | Fast search with tracking and overflow hints           | `packages/app/src/settings/shell.tsx` & CSS |
| UI Styling and Layout   | CSS container queries and utility classes for layout   | `packages/app/src/settings/settings.css` |

---

