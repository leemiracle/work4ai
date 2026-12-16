<!-- source: DeepWiki mcp.deepwiki.com · repo siteboon/claudecodeui · page 6 Configuration, Settings and Extensibility · fetched 2026-11-19 -->

# Configuration, Settings and Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/i18n/locales/de/settings.json](src/modules/i18n/locales/de/settings.json)
- [src/modules/i18n/locales/en/settings.json](src/modules/i18n/locales/en/settings.json)
- [src/modules/i18n/locales/es/settings.json](src/modules/i18n/locales/es/settings.json)
- [src/modules/i18n/locales/fr/settings.json](src/modules/i18n/locales/fr/settings.json)
- [src/modules/i18n/locales/id/settings.json](src/modules/i18n/locales/id/settings.json)
- [src/modules/i18n/locales/it/settings.json](src/modules/i18n/locales/it/settings.json)
- [src/modules/i18n/locales/ja/settings.json](src/modules/i18n/locales/ja/settings.json)
- [src/modules/i18n/locales/ko/settings.json](src/modules/i18n/locales/ko/settings.json)
- [src/modules/i18n/locales/ru/settings.json](src/modules/i18n/locales/ru/settings.json)
- [src/modules/i18n/locales/tr/settings.json](src/modules/i18n/locales/tr/settings.json)
- [src/modules/i18n/locales/zh-CN/settings.json](src/modules/i18n/locales/zh-CN/settings.json)
- [src/modules/i18n/locales/zh-TW/settings.json](src/modules/i18n/locales/zh-TW/settings.json)
- [src/modules/mcp/McpServerFormModal.tsx](src/modules/mcp/McpServerFormModal.tsx)
- [src/modules/plugins/PluginSettingsTab.tsx](src/modules/plugins/PluginSettingsTab.tsx)
- [src/modules/provider-auth/ProviderLoginModal.tsx](src/modules/provider-auth/ProviderLoginModal.tsx)
- [src/modules/settings/Settings.tsx](src/modules/settings/Settings.tsx)
- [src/shared/ui/ActionMenu.tsx](src/shared/ui/ActionMenu.tsx)

</details>



## Purpose and scope

This page maps the user-facing configuration areas and extensibility entry points in CloudCLI. It is an overview: settings and preferences shape the interface, authentication and credentials connect users to providers, and plugins extend the workspace. The settings translations expose areas including agents, appearance, API and tokens, tasks, notifications, plugins, and about; detailed implementation is covered by the child pages below. [src/modules/i18n/locales/en/settings.json:125-137]()

Sources: [src/modules/i18n/locales/en/settings.json:125-137]()

## Settings and configuration at a glance

The Settings interface groups configuration into named tabs, while Quick Settings offers a smaller set of frequently adjusted controls. The available labels cover appearance, tool display, and input behavior; other settings labels include account, permissions, MCP servers, skills, voice, notifications, and tasks. These labels describe the UI surface, not the implementation or persistence mechanism for each setting. [src/modules/i18n/locales/en/settings.json:3-9]()[src/modules/i18n/locales/en/settings.json:68-80]()[src/modules/i18n/locales/en/settings.json:125-140]()

**Diagram: Settings concepts mapped to translation keys**

```mermaid
flowchart LR
    UserSettings["User settings"]
    SettingsTabs["Settings tabs"]
    QuickSettings["Quick Settings"]
    Account["Account"]
    Permissions["Permissions"]
    MCP["MCP Servers"]
    Skills["Skills"]
    Appearance["Appearance"]
    Voice["Voice"]
    Notifications["Notifications"]
    Tasks["Tasks"]
    Plugins["Plugins"]
    ToolDisplay["Tool Display"]
    InputSettings["Input Settings"]

    UserSettings --> SettingsTabs
    UserSettings --> QuickSettings
    SettingsTabs --> Account
    SettingsTabs --> Permissions
    SettingsTabs --> MCP
    SettingsTabs --> Skills
    SettingsTabs --> Appearance
    SettingsTabs --> Voice
    SettingsTabs --> Notifications
    SettingsTabs --> Tasks
    SettingsTabs --> Plugins
    QuickSettings --> Appearance
    QuickSettings --> ToolDisplay
    QuickSettings --> InputSettings
```

Sources: [src/modules/i18n/locales/en/settings.json:3-9]()[src/modules/i18n/locales/en/settings.json:68-80]()[src/modules/i18n/locales/en/settings.json:125-140]()

For details, see [Settings Module and Tabs](#6.1) and [User Preferences and Quick Settings](#6.2).

## Authentication, credentials and provider access

The settings labels include an API & Tokens area, and the repository includes a provider login modal. Together, these point to a configuration surface for credentials and provider access; the available content here does not establish the underlying authentication flow or storage behavior. For those implementation details, see [Authentication, API Keys and Provider Login](#6.3). [src/modules/i18n/locales/en/settings.json:125-137]()[src/modules/provider-auth/ProviderLoginModal.tsx]()

Sources: [src/modules/i18n/locales/en/settings.json:125-137]()[src/modules/provider-auth/ProviderLoginModal.tsx]()

**Diagram: Credential and provider-login concepts mapped to code entities**

```mermaid
flowchart LR
    User["User"]
    SettingsTabs["Settings tabs"]
    APITokens["API & Tokens"]
    ProviderLogin["ProviderLoginModal.tsx"]
    ProviderAccess["Provider access"]

    User --> SettingsTabs
    SettingsTabs --> APITokens
    User --> ProviderLogin
    APITokens --> ProviderAccess
    ProviderLogin --> ProviderAccess
```

Sources: [src/modules/i18n/locales/en/settings.json:125-137]()[src/modules/provider-auth/ProviderLoginModal.tsx]()

## Extensibility and related configuration

The settings labels include Plugins and Tasks, while `PluginSettingsTab.tsx` defines recommended plugin entries, including official starter and terminal recommendations. The available source establishes the plugin settings UI and recommendations, but not the full plugin lifecycle or TaskMaster implementation. See [Plugin System](#6.4) for plugin details; consult the relevant task configuration documentation for TaskMaster specifics. [src/modules/i18n/locales/en/settings.json:125-137]()[src/modules/plugins/PluginSettingsTab.tsx:27-66]()

Sources: [src/modules/i18n/locales/en/settings.json:125-137]()[src/modules/plugins/PluginSettingsTab.tsx:27-66]()

Notifications are another settings area: the translated UI includes browser and desktop notification controls, event types, and webhook configuration labels. The webhook UI also exposes a signing-secret concept. Delivery behavior and failure handling are covered in [Notifications and Webhooks](#6.5). [src/modules/i18n/locales/en/settings.json:138-190]()

Sources: [src/modules/i18n/locales/en/settings.json:138-190]()

## Child pages

- [Settings Module and Tabs](#6.1) — Settings shell, tabs, and save status.
- [User Preferences and Quick Settings](#6.2) — Preference controls and persistence.
- [Authentication, API Keys and Provider Login](#6.3) — Authentication, credentials, and provider login.
- [Plugin System](#6.4) — Plugin manifests, installation, backends, and settings UI.
- [Notifications and Webhooks](#6.5) — Notification channels and webhook delivery.

Sources: [src/modules/i18n/locales/en/settings.json:68-80]()[src/modules/i18n/locales/en/settings.json:125-190]()[src/modules/plugins/PluginSettingsTab.tsx:27-66]()

---

