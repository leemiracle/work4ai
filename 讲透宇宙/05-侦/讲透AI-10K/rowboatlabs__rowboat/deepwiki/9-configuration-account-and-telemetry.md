<!-- source: DeepWiki mcp.deepwiki.com · repo rowboatlabs/rowboat · page 9 Configuration, Account and Telemetry · fetched 2026-11-19 -->

# Configuration, Account and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/ANALYTICS.md](apps/x/ANALYTICS.md)
- [apps/x/apps/renderer/src/hooks/useAnalyticsIdentity.ts](apps/x/apps/renderer/src/hooks/useAnalyticsIdentity.ts)
- [apps/x/apps/renderer/src/lib/analytics.ts](apps/x/apps/renderer/src/lib/analytics.ts)
- [apps/x/packages/core/src/analytics/model-providers.ts](apps/x/packages/core/src/analytics/model-providers.ts)
- [apps/x/packages/core/src/analytics/posthog.ts](apps/x/packages/core/src/analytics/posthog.ts)
- [apps/x/packages/core/src/analytics/usage.ts](apps/x/packages/core/src/analytics/usage.ts)
- [apps/x/packages/core/src/background-tasks/scheduler.ts](apps/x/packages/core/src/background-tasks/scheduler.ts)
- [apps/x/packages/core/src/config/config.ts](apps/x/packages/core/src/config/config.ts)
- [apps/x/packages/core/src/config/strictness_analyzer.ts](apps/x/packages/core/src/config/strictness_analyzer.ts)
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts](apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts)

</details>



This page provides a high-level overview of how Rowboat X manages its configuration, user accounts, billing, and analytics. It covers the workspace directory structure, various configuration files, and the telemetry system used for understanding application usage and performance. Detailed information on each topic is available in linked child pages.

## Workspace and Config Files

Rowboat X stores all user-specific data and configuration within a local workspace, by default located at `~/.rowboat/`. This directory can be customized via the `ROWBOAT_WORKDIR` environment variable [apps/x/packages/core/src/config/config.ts:5-23](). The application ensures the necessary subdirectories, such as `config/`, `agents/`, and `knowledge/`, exist on startup [apps/x/packages/core/src/config/config.ts:25-32]().

The `config/` subdirectory houses various JSON files that control different aspects of the application, including AI model settings (`models.json`), tool integrations (`mcp.json`, `composio.json`), note creation strictness (`note_creation.json`), and application-specific preferences (`app_settings.json`). Default configurations are created if they don't exist, for example, `note_creation.json` is initialized with a "medium" strictness [apps/x/packages/core/src/config/config.ts:38-41]() and `gmail_sync.json` with a default email backfill limit [apps/x/packages/core/src/config/config.ts:48-53]().

For details on the workspace layout, specific configuration files, and security settings, see [Workspace and Config Files](#9.1).

**Workspace Directory Layout**

```mermaid
graph TD
    WorkDir["~/.rowboat/ (WorkDir)"]
    subgraph "Configuration"
        ConfigDir["config/"]
        ModelsJson["models.json"]
        McpJson["mcp.json"]
        ComposioJson["composio.json"]
        NoteCreationJson["note_creation.json"]
        AppSettingsJson["app_settings.json"]
        GmailSyncJson["gmail_sync.json"]
        ChromePluginJson["chrome-plugin.json"]
    end
    subgraph "Data"
        AgentsDir["agents/"]
        KnowledgeDir["knowledge/"]
        RunsDir["runs/"]
        ChromeSyncDir["chrome_sync/"]
    end

    WorkDir --> ConfigDir
    WorkDir --> AgentsDir
    WorkDir --> KnowledgeDir
    WorkDir --> RunsDir
    WorkDir --> ChromeSyncDir

    ConfigDir --> ModelsJson
    ConfigDir --> McpJson
    ConfigDir --> ComposioJson
    ConfigDir --> NoteCreationJson
    ConfigDir --> AppSettingsJson
    ConfigDir --> GmailSyncJson
    ConfigDir --> ChromePluginJson
```
Sources: [apps/x/packages/core/src/config/config.ts:5-57](), [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:14-15]()

## Account, Billing and Credits

Rowboat X integrates with a billing service to manage user accounts, hosted model credits, and subscription plans. The application handles events related to credit exhaustion and displays appropriate billing error dialogs to the user. User account settings and billing information are accessible through the application's UI. The `oauth-client.ts` utility manages OAuth 2.0 with PKCE for secure service connections, including token exchanges and dynamic client registration [apps/x/packages/core/src/auth/oauth-client.ts:97-121](). The `getAccessToken` function is responsible for resolving Rowboat provider tokens and handling background refreshes [apps/x/packages/core/src/auth/tokens.ts:44-62]().

For a detailed explanation of Rowboat accounts, billing mechanisms, credit management, and the user interface for account settings, refer to [Account, Billing and Credits](#9.2).

## Analytics and Telemetry

Rowboat X uses PostHog for analytics and telemetry, capturing events related to LLM token usage, identity, and authentication. The system ensures that events from both the renderer (`posthog-js`) and main (`posthog-node`) processes are attributed to the same user by sharing a stable `distinct_id` derived from an `installationId` stored in `~/.rowboat/config/installation.json` [apps/x/ANALYTICS.md:5-8]().

Upon Rowboat sign-in, `posthog.identify(rowboatUserId)` is called in both processes to link anonymous events to the identified user, and `alias()` is used to retroactively connect historical anonymous events [apps/x/ANALYTICS.md:9-13](). On every app startup, the main process re-identifies the user if Rowboat tokens exist, ensuring person properties like plan and status are refreshed [apps/x/ANALYTICS.md:14-16]().

All PostHog events automatically include `app_version` and `platform: 'desktop'` [apps/x/ANALYTICS.md:19-20](). LLM usage is captured with detailed properties such as `use_case`, `sub_use_case`, `agent_name`, `model`, `provider`, and token counts (`input_tokens`, `output_tokens`, `total_tokens`) [apps/x/ANALYTICS.md:21-37](). The `captureLlmUsage` function maps provider instance IDs to their flavors for consistent reporting [apps/x/packages/core/src/analytics/usage.ts:28-33]().

**Analytics Event Flow**

```mermaid
graph TD
    UserAction["User Action in App"] --> RendererProcess["Renderer Process (posthog-js)"]
    AgentExecution["Agent Execution / LLM Call"] --> MainProcess["Main Process (posthog-node)"]

    subgraph "Identity Management"
        InstallationId["~/.rowboat/config/installation.json (installationId)"]
        AnonymousDistinctId["Anonymous distinct_id"]
        RowboatSignIn["Rowboat Sign-in (oauth:didConnect)"]
        RowboatUserId["Rowboat User ID"]
    end

    InstallationId --> AnonymousDistinctId
    AnonymousDistinctId --> RendererProcess
    AnonymousDistinctId --> MainProcess

    RowboatSignIn --> RowboatUserId
    RowboatUserId --> IdentifyRenderer["posthog.identify(userId) in Renderer"]
    RowboatUserId --> IdentifyMain["posthog.identify(userId) in Main"]
    IdentifyMain --> AliasCall["posthog.alias()"]

    RendererProcess --> CaptureEventRenderer["posthog.capture()"]
    MainProcess --> CaptureEventMain["posthog.capture()"]

    CaptureEventRenderer --> PostHogServer["PostHog Server"]
    CaptureEventMain --> PostHogServer

    subgraph "LLM Usage Reporting"
        LlmCall["LLM Call"]
        CaptureLlmUsage["captureLlmUsage()"]
        UseCase["use_case"]
        SubUseCase["sub_use_case"]
        AgentName["agent_name"]
        Model["model"]
        ProviderId["provider (instance ID)"]
        ProviderFlavor["provider (flavor)"]
        TokenCounts["input_tokens, output_tokens, total_tokens"]
    end

    LlmCall --> CaptureLlmUsage
    CaptureLlmUsage --> UseCase
    CaptureLlmUsage --> SubUseCase
    CaptureLlmUsage --> AgentName
    CaptureLlmUsage --> Model
    CaptureLlmUsage --> ProviderId
    ProviderId --maps to--> ProviderFlavor
    CaptureLlmUsage --> TokenCounts
    CaptureLlmUsage --> CaptureEventMain
```
Sources: [apps/x/ANALYTICS.md:1-76](), [apps/x/packages/core/src/analytics/posthog.ts:1-134](), [apps/x/apps/renderer/src/lib/analytics.ts:1-24](), [apps/x/apps/renderer/src/hooks/useAnalyticsIdentity.ts:1-89](), [apps/x/packages/core/src/analytics/usage.ts:23-48](), [apps/x/packages/core/src/analytics/model-providers.ts:48-51]()

For a comprehensive overview of the analytics wiring, event taxonomy, identity management, and reporting, see [Analytics and Telemetry](#9.3).

---

