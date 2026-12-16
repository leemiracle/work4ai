<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · extra page Settings, Extensions, Admin, and Other Pages · fetched 2026-11-16 -->

# Settings, Extensions, Admin, and Other Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/product/ironclaw_webui/frontend/src/components/marquee-text.test.tsx](crates/product/ironclaw_webui/frontend/src/components/marquee-text.test.tsx)
- [crates/product/ironclaw_webui/frontend/src/components/marquee-text.tsx](crates/product/ironclaw_webui/frontend/src/components/marquee-text.tsx)
- [crates/product/ironclaw_webui/frontend/src/design-system/inline-notice.test.tsx](crates/product/ironclaw_webui/frontend/src/design-system/inline-notice.test.tsx)
- [crates/product/ironclaw_webui/frontend/src/design-system/inline-notice.tsx](crates/product/ironclaw_webui/frontend/src/design-system/inline-notice.tsx)
- [crates/product/ironclaw_webui/frontend/src/design-system/search-field.test.tsx](crates/product/ironclaw_webui/frontend/src/design-system/search-field.test.tsx)
- [crates/product/ironclaw_webui/frontend/src/design-system/search-field.tsx](crates/product/ironclaw_webui/frontend/src/design-system/search-field.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/admin/admin-page.test.ts](crates/product/ironclaw_webui/frontend/src/pages/admin/admin-page.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/admin/components/configuration-tab.test.ts](crates/product/ironclaw_webui/frontend/src/pages/admin/components/configuration-tab.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/admin/components/configuration-tab.tsx](crates/product/ironclaw_webui/frontend/src/pages/admin/components/configuration-tab.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/admin/components/user-actions.test.ts](crates/product/ironclaw_webui/frontend/src/pages/admin/components/user-actions.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/admin/components/user-detail.tsx](crates/product/ironclaw_webui/frontend/src/pages/admin/components/user-detail.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/admin/components/user-secrets-panel.test.ts](crates/product/ironclaw_webui/frontend/src/pages/admin/components/user-secrets-panel.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/admin/components/users-tab.tsx](crates/product/ironclaw_webui/frontend/src/pages/admin/components/users-tab.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/admin/lib/admin-api.test.ts](crates/product/ironclaw_webui/frontend/src/pages/admin/lib/admin-api.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/automations/automations-page.tsx](crates/product/ironclaw_webui/frontend/src/pages/automations/automations-page.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/automations/components/notification-channels-panel.test.ts](crates/product/ironclaw_webui/frontend/src/pages/automations/components/notification-channels-panel.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/automations/components/notification-channels-panel.tsx](crates/product/ironclaw_webui/frontend/src/pages/automations/components/notification-channels-panel.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/automations/hooks/useDevicePush.ts](crates/product/ironclaw_webui/frontend/src/pages/automations/hooks/useDevicePush.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/hooks/useChannelOnboarding.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/hooks/useChannelOnboarding.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/extensions/components/channels-tab.test.ts](crates/product/ironclaw_webui/frontend/src/pages/extensions/components/channels-tab.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/extensions/components/channels-tab.tsx](crates/product/ironclaw_webui/frontend/src/pages/extensions/components/channels-tab.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/extensions/components/configure-modal.test.ts](crates/product/ironclaw_webui/frontend/src/pages/extensions/components/configure-modal.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/extensions/components/configure-modal.tsx](crates/product/ironclaw_webui/frontend/src/pages/extensions/components/configure-modal.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/extensions/components/registry-tab.test.ts](crates/product/ironclaw_webui/frontend/src/pages/extensions/components/registry-tab.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/extensions/components/registry-tab.tsx](crates/product/ironclaw_webui/frontend/src/pages/extensions/components/registry-tab.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/extensions/components/tools-tab.tsx](crates/product/ironclaw_webui/frontend/src/pages/extensions/components/tools-tab.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/extensions/extensions-page.test.ts](crates/product/ironclaw_webui/frontend/src/pages/extensions/extensions-page.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/extensions/extensions-page.tsx](crates/product/ironclaw_webui/frontend/src/pages/extensions/extensions-page.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/extensions/hooks/useExtensions-oauth.test.ts](crates/product/ironclaw_webui/frontend/src/pages/extensions/hooks/useExtensions-oauth.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/extensions/hooks/useExtensions.ts](crates/product/ironclaw_webui/frontend/src/pages/extensions/hooks/useExtensions.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/extensions/hooks/useSetupLanding.test.tsx](crates/product/ironclaw_webui/frontend/src/pages/extensions/hooks/useSetupLanding.test.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/jobs/jobs-page.tsx](crates/product/ironclaw_webui/frontend/src/pages/jobs/jobs-page.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/login/components/oauth-provider-buttons.tsx](crates/product/ironclaw_webui/frontend/src/pages/login/components/oauth-provider-buttons.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/login/login-page.test.ts](crates/product/ironclaw_webui/frontend/src/pages/login/login-page.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/login/login-page.tsx](crates/product/ironclaw_webui/frontend/src/pages/login/login-page.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/logs/logs-page.test.ts](crates/product/ironclaw_webui/frontend/src/pages/logs/logs-page.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/logs/logs-page.tsx](crates/product/ironclaw_webui/frontend/src/pages/logs/logs-page.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/onboarding/onboarding-page.tsx](crates/product/ironclaw_webui/frontend/src/pages/onboarding/onboarding-page.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/page-inline-notice.test.ts](crates/product/ironclaw_webui/frontend/src/pages/page-inline-notice.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/projects/hooks/useProjectInspector.ts](crates/product/ironclaw_webui/frontend/src/pages/projects/hooks/useProjectInspector.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/projects/projects-page.tsx](crates/product/ironclaw_webui/frontend/src/pages/projects/projects-page.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/components/model-selection-policy-editor.test.tsx](crates/product/ironclaw_webui/frontend/src/pages/settings/components/model-selection-policy-editor.test.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/components/model-selection-policy-editor.tsx](crates/product/ironclaw_webui/frontend/src/pages/settings/components/model-selection-policy-editor.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/components/provider-components.test.ts](crates/product/ironclaw_webui/frontend/src/pages/settings/components/provider-components.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/components/provider-management.tsx](crates/product/ironclaw_webui/frontend/src/pages/settings/components/provider-management.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/components/restart-banner.tsx](crates/product/ironclaw_webui/frontend/src/pages/settings/components/restart-banner.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/components/settings-toolbar.test.ts](crates/product/ironclaw_webui/frontend/src/pages/settings/components/settings-toolbar.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/components/settings-toolbar.tsx](crates/product/ironclaw_webui/frontend/src/pages/settings/components/settings-toolbar.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/components/skills-tab.test.ts](crates/product/ironclaw_webui/frontend/src/pages/settings/components/skills-tab.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/components/skills-tab.tsx](crates/product/ironclaw_webui/frontend/src/pages/settings/components/skills-tab.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/components/tools-tab.test.ts](crates/product/ironclaw_webui/frontend/src/pages/settings/components/tools-tab.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/components/tools-tab.tsx](crates/product/ironclaw_webui/frontend/src/pages/settings/components/tools-tab.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/hooks/useLlmProviders.ts](crates/product/ironclaw_webui/frontend/src/pages/settings/hooks/useLlmProviders.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/hooks/useProviderLogin.ts](crates/product/ironclaw_webui/frontend/src/pages/settings/hooks/useProviderLogin.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/hooks/useUserModelPreference.ts](crates/product/ironclaw_webui/frontend/src/pages/settings/hooks/useUserModelPreference.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/lib/settings-api.test.ts](crates/product/ironclaw_webui/frontend/src/pages/settings/lib/settings-api.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/lib/settings-api.ts](crates/product/ironclaw_webui/frontend/src/pages/settings/lib/settings-api.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/settings-page.tsx](crates/product/ironclaw_webui/frontend/src/pages/settings/settings-page.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/workspace/components/workspace-presentation.test.tsx](crates/product/ironclaw_webui/frontend/src/pages/workspace/components/workspace-presentation.test.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/workspace/components/workspace-sidebar.tsx](crates/product/ironclaw_webui/frontend/src/pages/workspace/components/workspace-sidebar.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/workspace/workspace-page.tsx](crates/product/ironclaw_webui/frontend/src/pages/workspace/workspace-page.tsx)
- [crates/product/ironclaw_webui/frontend/src/styles/app.css](crates/product/ironclaw_webui/frontend/src/styles/app.css)

</details>



This page provides full technical documentation for the management surfaces, administrative control planes, extensions registry, and auxiliary operational pages within the IronClaw WebChat v2 application (`ironclaw_webui`). These interfaces deliver granular control over agent capabilities, LLM providers, user lifecycles, and autonomous workspace tasks.

---

## 1. Settings Management System

The settings interface (`crates/product/ironclaw_webui/frontend/src/pages/settings/settings-page.tsx`) organizes user and operator preferences across specialized tabs, supported by a global toolbar providing search filtering, JSON export, and settings import [crates/product/ironclaw_webui/frontend/src/pages/settings/components/settings-toolbar.tsx:57-66]().

### Tools Tab and Auto-Approve Policies
The `ToolsTab` component manages tool-level execution permissions (`default`, `always_allow`, `ask_each_time`, `disabled`) and global auto-approval thresholds [crates/product/ironclaw_webui/frontend/src/pages/settings/components/tools-tab.tsx:71-93, 165-181]().
- **Auto-Approve Toggle**: Governs `agent.auto_approve_tools`. Absent configurations default to `true` (mirrors backend `AUTO_APPROVE_DEFAULT_ENABLED`) [crates/product/ironclaw_webui/frontend/src/pages/settings/components/tools-tab.tsx:41-48]().
- **Tool Locking**: Locked tools (`tool.locked`) render an icon indicator and display a read-only `Badge` instead of an interactive `SelectMenu` [crates/product/ironclaw_webui/frontend/src/pages/settings/components/tools-tab.tsx:86-160]().

### Settings Toolbar, Import, and Export
The `SettingsToolbar` component handles settings file serialization and batch updates [crates/product/ironclaw_webui/frontend/src/pages/settings/components/settings-toolbar.tsx:57-66]().
- **JSON Export**: Downloads current state objects as `ironclaw-settings.json` via blob saving utilities [crates/product/ironclaw_webui/frontend/src/pages/settings/components/settings-toolbar.tsx:31-36, 88-92]().
- **JSON Import**: Validates payload structures using `isSettingsImportPayload` before passing updates to `onImport` [crates/product/ironclaw_webui/frontend/src/pages/settings/components/settings-toolbar.tsx:23-29, 94-115](). Unsupported schemas throw `NoSupportedSettingsImportError` [crates/product/ironclaw_webui/frontend/src/pages/settings/components/settings-toolbar.tsx:104-107]().

```mermaid
graph TD
    SettingsToolbar["SettingsToolbar"] -->|Handle Export| DownloadJSON["downloadJson()"]
    SettingsToolbar -->|Handle Import| FileReader["readJsonFile()"]
    FileReader --> Validate["isSettingsImportPayload()"]
    Validate -->|Valid| OnImport["onImport(payload)"]
    Validate -->|No Supported Import| ErrorHandler["NoSupportedSettingsImportError"]
    
    subsource["Sources: crates/product/ironclaw_webui/frontend/src/pages/settings/components/settings-toolbar.tsx"]
```
> Sources: [`crates/product/ironclaw_webui/frontend/src/pages/settings/components/settings-toolbar.tsx:23-115`]()

---

## 2. Extension Ecosystem and Configuration Modals

The extensions page (`crates/product/ironclaw_webui/frontend/src/pages/extensions/extensions-page.tsx`) features tabbed navigation for the extension registry (`RegistryTab`), messaging channels (`ChannelsTab`), and first-party/WASM tools (`ToolsTab`) [crates/product/ironclaw_webui/frontend/src/pages/extensions/extensions-page.test.ts:8-12]().

### Extension Configuration and OAuth Ceremony (`ConfigureModal`)
The `ConfigureModal` component handles authentication setups, API credential inputs, and OAuth authorization flows [crates/product/ironclaw_webui/frontend/src/pages/extensions/components/configure-modal.tsx:44-53]().
- **OAuth Popups**: Initiates OAuth sequences by opening an isolated popup window (`window.open`), verifying that popup blockers have not intercepted the navigation [crates/product/ironclaw_webui/frontend/src/pages/extensions/components/configure-modal.tsx:148-164]().
- **Query Invalidation**: Upon successful configuration, triggers transactional query invalidations across `extensions`, `extension-registry`, and `extension-setup` cache keys [crates/product/ironclaw_webui/frontend/src/pages/extensions/components/configure-modal.tsx:85-96]().

```mermaid
graph TD
    ConfigureModal["ConfigureModal"] -->|Click OAuth| OpenPopup["window.open()"]
    OpenPopup --> CheckBlocker{"Popup Blocked?"}
    CheckBlocker -->|Yes| SurfaceError["Set popupBlockedError"]
    CheckBlocker -->|No| MutateOauth["useOauthSetup.mutate()"]
    MutateOauth --> ServerCallback["Server-Owned OAuth Continuation"]
    ServerCallback --> Invalidate["QueryClient.invalidateQueries()"]

    sources_conf["Sources: crates/product/ironclaw_webui/frontend/src/pages/extensions/components/configure-modal.tsx"]
```
> Sources: [`crates/product/ironclaw_webui/frontend/src/pages/extensions/components/configure-modal.tsx:85-164`]()

---

## 3. Administrative Control Plane

Administrative views provide user role management, account provisioning, and cluster-wide configuration group storage.

### User Management (`users-tab.tsx`)
The `AdminUsersTabView` and `UserRow` components manage membership, active/suspended account statuses, and admin role assignments [crates/product/ironclaw_webui/frontend/src/pages/admin/components/users-tab.tsx:156-188]().
- **Token Generation**: Mints one-time authentication tokens, displaying them through `TokenBanner` with clipboard integration [crates/product/ironclaw_webui/frontend/src/pages/admin/components/users-tab.tsx:35-65]().
- **Last Admin Guard**: Evaluates backend error payloads for `last_admin` indicators, presenting specialized validation feedback to prevent privilege lockout [crates/product/ironclaw_webui/frontend/src/pages/admin/components/user-actions.test.ts:175-177]().

### Configuration Groups (`configuration-tab.tsx`)
The `AdminConfigurationTab` renders administrative configuration sections, backed by optimistic concurrency controls and revision tracking [crates/product/ironclaw_webui/frontend/src/pages/admin/components/configuration-tab.tsx:11-39]().
- **Revision Locking**: The `buildConfigurationSaveMutation` function bundles the loaded group `revision` and client-generated `idempotencyKey` with form values [crates/product/ironclaw_webui/frontend/src/pages/admin/components/configuration-tab.tsx:42-52]().
- **Conflict Handling**: HTTP `409` conflicts trigger `admin.configuration.saveConflict` messaging, prompting the operator to refresh and retry safely [crates/product/ironclaw_webui/frontend/src/pages/admin/components/configuration-tab.test.ts:162-166]().

```mermaid
graph TD
    ConfigurationGroup["ConfigurationGroup"] -->|Submit Form| BuildMutation["buildConfigurationSaveMutation()"]
    BuildMutation -->|Payload with Revision & IdempotencyKey| StateSave["state.save()"]
    StateSave -->|HTTP 409 Conflict| ConflictError["configurationSaveErrorMessageKey() -> saveConflict"]
    StateSave -->|Success| SuccessState["Set Saved Status & Reset Dirty Set"]

    sources_config["Sources: crates/product/ironclaw_webui/frontend/src/pages/admin/components/configuration-tab.tsx"]
```
> Sources: [`crates/product/ironclaw_webui/frontend/src/pages/admin/components/configuration-tab.tsx:42-111`]()

---

## 4. Operational and Workspace Surfaces

### Login Page (`login-page.tsx`)
The authentication gateway handles multi-provider OAuth buttons and gateway token connections [crates/product/ironclaw_webui/frontend/src/pages/login/login-page.test.ts:82-98]().
- **Local-Dev Status Hint**: Conditionally displays deployment hints (`ironclaw status`) only when zero OAuth providers are configured *and* the browser origin matches a loopback address (`isLoopbackBrowserOrigin`) [crates/product/ironclaw_webui/frontend/src/pages/login/login-page.test.ts:53-76]().
- **Button Weighting**: The gateway token form's "Connect" action renders with a neutral visual variant rather than a primary blue-gradient CTA to maintain balanced hierarchy with SSO buttons [crates/product/ironclaw_webui/frontend/src/pages/login/login-page.test.ts:113-123]().

### Other Pages Summary
- **Logs (`logs-page.tsx`)**: Streams raw structured JSON and plain-text logging outputs from system subsystems.
- **Projects (`projects-page.tsx`)**: Organizes isolated multi-file development objectives and context boundaries.
- **Jobs (`jobs-page.tsx`)**: Exposes the active agent process journal, lease states, and execution histories.
- **Workspace (`workspace-page.tsx`)**: Manages hybrid FTS and vector memory segments, personality identity files (`SOUL.md`, `AGENTS.md`), and document indexes.
- **Automations (`automations-page.tsx`)**: Controls cron schedules, event triggers, and notification channel integrations [crates/product/ironclaw_webui/frontend/src/pages/page-inline-notice.test.ts:17-48]().

---

