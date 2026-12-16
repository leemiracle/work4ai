<!-- source: DeepWiki mcp.deepwiki.com · repo stablyai/orca · page 7 Settings · fetched 2026-11-17 -->

# Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/site/content/docs/agents/native-chat.mdx](docs/site/content/docs/agents/native-chat.mdx)
- [docs/site/content/docs/settings.mdx](docs/site/content/docs/settings.mdx)
- [src/main/keybindings/keybinding-file-parser.ts](src/main/keybindings/keybinding-file-parser.ts)
- [src/main/keybindings/keybinding-file.test.ts](src/main/keybindings/keybinding-file.test.ts)
- [src/main/keybindings/keybinding-file.ts](src/main/keybindings/keybinding-file.ts)
- [src/main/keybindings/keybinding-service.test.ts](src/main/keybindings/keybinding-service.test.ts)
- [src/main/keybindings/keybinding-service.ts](src/main/keybindings/keybinding-service.ts)
- [src/main/persistence/persistence-cohort-and-identity-migration.test.ts](src/main/persistence/persistence-cohort-and-identity-migration.test.ts)
- [src/renderer/src/web/preload-api/web-keybinding-normalization.ts](src/renderer/src/web/preload-api/web-keybinding-normalization.ts)
- [src/renderer/src/web/preload-api/web-keybindings-api.ts](src/renderer/src/web/preload-api/web-keybindings-api.ts)
- [src/renderer/src/web/web-preload-api-keybindings.test.ts](src/renderer/src/web/web-preload-api-keybindings.test.ts)
- [src/shared/default-global-settings.ts](src/shared/default-global-settings.ts)
- [src/shared/global-settings-base.ts](src/shared/global-settings-base.ts)
- [src/shared/global-settings-types.ts](src/shared/global-settings-types.ts)
- [src/shared/keybindings/definitions-core-1.ts](src/shared/keybindings/definitions-core-1.ts)
- [src/shared/keybindings/definitions.ts](src/shared/keybindings/definitions.ts)
- [src/shared/keybindings/effective.ts](src/shared/keybindings/effective.ts)
- [src/shared/keybindings/formatting.ts](src/shared/keybindings/formatting.ts)

</details>



The Settings panel in Orca provides a centralized interface for configuring application behavior, appearance, terminal defaults, repository configurations, AI agents, and integration features. These settings are persisted locally through the main process persistence layer via `GlobalSettings` [src/shared/global-settings-types.ts:51-125](), ensuring durable storage and synchronization between the React renderer UI and the Electron main process.

---

## Configuration Architecture

Orca uses a unified `GlobalSettings` data structure [src/shared/global-settings-types.ts:51-125]() initialized with comprehensive defaults [src/shared/default-global-settings.ts:37-137]() to manage user preferences. The Settings UI organizes panes via navigation metadata and search indices, allowing users to filter settings via keyboard shortcuts and keyword matching [docs/site/content/docs/settings.mdx:5-32]().

### Settings Data Flow Pattern

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space: Settings UI & Store"]
        UI["SettingsPanel"]
        Store["useAppStore"]
        Nav["SettingsNavigationMetadata"]
        UI -->|"invokes action"| Store
        UI -->|"builds metadata"| Nav
    end

    subgraph CodeEntitySpace ["Code Entity Space: IPC & Persistence"]
        Store -->|"IPC request"| IPC["window.api.settings.update"]
        IPC -->|"ipcMain handle"| Persister["Store"]
        Persister -->|"atomic write"| Disk["orca-data.json"]
    end
```
Sources: [src/shared/global-settings-types.ts:51-125](), [src/shared/default-global-settings.ts:37-137]()

---

## Settings Panes Overview

Orca’s Settings UI is composed of specialized panes grouped by functional domains, covering capabilities, setup, workflows, interface preferences, and remote connections [docs/site/content/docs/settings.mdx:5-83]().

| Pane Group | Description | Key Sections |
| :--- | :--- | :--- |
| **Capabilities** | AI and Workflow features | `agents`, `orchestration`, `computer-use`, `voice`, `linear` |
| **Set Up** | Core application configuration | `orca-account`, `setup-guide`, `general`, `integrations`, `mobile` |
| **Workflows** | Developer productivity tools | `automations`, `artifacts`, `share-skills`, `floating-workspace`, `shortcuts` |
| **Interface** | Visual and UX preferences | `appearance`, `terminal`, `browser`, `notifications` |
| **Remote** | Connection and environment management | `ssh`, `servers`, `developer-permissions`, `advanced` |

Sources: [docs/site/content/docs/settings.mdx:5-83]()

---

## Appearance & General Settings

This pane governs preferences related to the general UI, themes, zoom, language selection, version display, update/restart behavior, and the experimental feature pane [docs/site/content/docs/settings.mdx:7-33](). Global defaults are defined in `buildDefaultSettings` [src/shared/default-global-settings.ts:23-36]().

For details on UI themes, zoom, language, version display, update/restart UX, and the experimental pane, see [Appearance & General Settings](#7.1).

Sources: [src/shared/default-global-settings.ts:23-36](), [docs/site/content/docs/settings.mdx:7-33]()

---

## Terminal & Repository Settings

The Terminal system allows deep configuration of integrated `xterm.js` instances, hook editors, worktree defaults, font weights, scrollback policies, and mobile pairing [docs/site/content/docs/settings.mdx:42-57]().

For details on terminal settings, repository configuration, hook editors, and the mobile pairing pane, see [Terminal & Repository Settings](#7.2).

Sources: [docs/site/content/docs/settings.mdx:42-57]()

---

## Agent & AI Settings

Manages agent platform settings, agent catalogs, skill discovery, managed account services (such as Claude and Codex integrations), and rate-limit displays [docs/site/content/docs/settings.mdx:58-73]().

For details, see [Agent & AI Settings](#7.3).

Sources: [docs/site/content/docs/settings.mdx:58-73]()

---

## Voice, Dictation, and Speech Models

This section covers speech subsystem configuration, model catalogs, STT worker architecture, and dictation UI preferences on desktop and mobile clients [src/shared/default-global-settings.ts:35]().

For details, see [Voice, Dictation, and Speech Models](#7.4).

Sources: [src/shared/default-global-settings.ts:35]()

---

## Developer Permissions & Security

Orca manages OS-level permissions required for developer tools, particularly on macOS. The permission subsystem tracks and requests access across multiple developer features via IPC handlers and notification hooks.

### Permission Lifecycle Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space: Developer Permissions UI"]
        UI["DeveloperPermissionsPane"]
        Notice["useMacosTccPromptNotice"]
        UI -->|"triggers permission request"| Req["requestPermission"]
    end

    subgraph CodeEntitySpace ["Code Entity Space: IPC & OS Primitives"]
        Req --> IPC["DeveloperPermissionsIpc"]
        IPC --> TCC["systemPreferences.askForMediaAccess"]
        IPC --> FDA["getMacosFullDiskAccessStatus"]
        Notice --> Sub["subscribeToMacosTccPromptNotice"]
        Sub --> Tally["macosTccPromptNoticeTracker"]
    end
```
Sources: [docs/site/content/docs/settings.mdx:5-83]()

---

## Onboarding Checklist

Orca includes a setup guide tracked via settings navigation metadata. This guide surfaces at the top of the Settings sidebar until all setup milestones are completed.

Sources: [docs/site/content/docs/settings.mdx:5-33]()

---

For in-depth technical details on each domain, please see the dedicated child pages:

- [Appearance & General Settings](#7.1)
- [Terminal & Repository Settings](#7.2)
- [Agent & AI Settings](#7.3)
- [Voice, Dictation, and Speech Models](#7.4)

Sources:
[src/shared/global-settings-types.ts:51-125](),
[src/shared/default-global-settings.ts:23-137](),
[docs/site/content/docs/settings.mdx:5-83]()

---

