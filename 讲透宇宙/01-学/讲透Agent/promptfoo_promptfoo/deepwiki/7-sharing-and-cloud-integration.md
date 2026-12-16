<!-- source: DeepWiki mcp.deepwiki.com · repo promptfoo/promptfoo · page 7 Sharing and Cloud Integration · fetched 2026-11-13 -->

# Sharing and Cloud Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/src/hooks/useEmailVerification.test.ts](src/app/src/hooks/useEmailVerification.test.ts)
- [src/app/src/hooks/useEmailVerification.ts](src/app/src/hooks/useEmailVerification.ts)
- [src/app/src/pages/redteam/setup/components/EmailVerificationDialog.tsx](src/app/src/pages/redteam/setup/components/EmailVerificationDialog.tsx)
- [src/commands/auth.ts](src/commands/auth.ts)
- [src/commands/share.ts](src/commands/share.ts)
- [src/configTypes.ts](src/configTypes.ts)
- [src/globalConfig/accounts.ts](src/globalConfig/accounts.ts)
- [src/globalConfig/cloud.ts](src/globalConfig/cloud.ts)
- [src/server/routes/user.ts](src/server/routes/user.ts)
- [src/share.ts](src/share.ts)
- [src/telemetry.ts](src/telemetry.ts)
- [src/types/email.ts](src/types/email.ts)
- [src/util/cloud.ts](src/util/cloud.ts)
- [test/commands/auth.test.ts](test/commands/auth.test.ts)
- [test/commands/share.test.ts](test/commands/share.test.ts)
- [test/globalConfig/accounts.test.ts](test/globalConfig/accounts.test.ts)
- [test/globalConfig/cloud.test.ts](test/globalConfig/cloud.test.ts)
- [test/redteam/integration/promptfooconfig.yaml](test/redteam/integration/promptfooconfig.yaml)
- [test/redteam/integration/test.sh](test/redteam/integration/test.sh)
- [test/share.test.ts](test/share.test.ts)
- [test/telemetry.test.ts](test/telemetry.test.ts)
- [test/util/cloud.test.ts](test/util/cloud.test.ts)

</details>



This page covers how promptfoo uploads evaluation results to a remote server, generates shareable URLs, and manages authenticated access to the promptfoo Cloud service. It includes the sharing pipeline for both standard evaluations and model audits, the `CloudConfig` singleton, cloud API utilities, and the `auth` CLI commands.

For details on the CLI commands that trigger sharing (e.g., `promptfoo eval --share`, `promptfoo share`), see page [CLI System](#4). For details on the web UI that displays shared evaluations, see page [Web Interface](#6). For details on self-hosting the promptfoo server, see page [Self-Hosting and Deployment](#9.4).

---

## System Overview

The sharing and cloud integration system has three distinct concerns that work together:

1.  **Sharing** — uploading eval results or model audit results to a remote server and returning a URL.
2.  **Cloud Configuration** — storing and retrieving the API key, API host, app URL, and team/org context.
3.  **Cloud API Utilities** — making authenticated HTTP calls to the cloud API for providers, configs, permissions, etc.

**System context diagram**

```mermaid
graph TD
    CLI["CLI Commands\n(share, auth, eval)"]
    Share["src/share.ts\ncreateShareableUrl\ncreateShareableModelAuditUrl"]
    CloudCfg["src/globalConfig/cloud.ts\nCloudConfig singleton"]
    CloudUtil["src/util/cloud.ts\nmakeRequest\ncheckCloudPermissions"]
    RemoteAPI["Remote API\n(promptfoo.app or self-hosted)"]
    GlobalCfg["src/globalConfig/globalConfig.ts\nreadGlobalConfig"]

    CLI --> Share
    CLI --> CloudCfg
    Share --> CloudCfg
    Share --> CloudUtil
    CloudUtil --> CloudCfg
    CloudUtil --> RemoteAPI
    Share --> RemoteAPI
    CloudCfg --> GlobalCfg
```

Sources: [src/share.ts:1-24](), [src/util/cloud.ts:1-17](), [src/globalConfig/cloud.ts:1-13]()

---

## Sharing System

For a deep dive into the chunked upload mechanism and rollback logic, see [Sharing System](#7.1).

### Entry Points

| Function | File | Purpose |
| :--- | :--- | :--- |
| `createShareableUrl()` | `src/share.ts` | Share an `Eval` record, return URL |
| `createShareableModelAuditUrl()` | `src/share.ts` | Share a `ModelAudit` record, return URL |
| `isSharingEnabled()` | `src/share.ts` | Check whether sharing is configured for an eval |
| `isModelAuditSharingEnabled()` | `src/share.ts` | Check whether model audit sharing is configured |
| `hasEvalBeenShared()` | `src/share.ts` | Check if an eval already exists on the remote |
| `hasModelAuditBeenShared()` | `src/share.ts` | Check if a model audit already exists on the remote |

Sources: [src/share.ts:53-73](), [src/share.ts:75-89](), [src/commands/share.ts:25-38](), [src/commands/share.ts:40-53]()

### `isSharingEnabled()` Logic

The function checks three sources in order. Any one being truthy returns `true`:

1.  `eval.config.sharing.apiBaseUrl` is set (per-eval config) [src/share.ts:54-55]().
2.  `getShareApiBaseUrl()` returns a URL that does **not** contain `api.promptfoo.app` (i.e., it is a custom self-hosted URL) [src/share.ts:56-66]().
3.  `cloudConfig.isEnabled()` returns `true` (an API key is present) [src/share.ts:58-70]().

Sources: [src/share.ts:53-73]()

### Chunked Upload Mechanism

`sendChunkedResults` (invoked via `createShareableUrl`) handles large eval result sets by calculating an adaptive chunk size based on the largest result sample [src/share.ts:111-122](). It handles network timeouts or payload size errors by recursively splitting chunks in half. Large media assets are handled via `uploadBlobRefsForShare` or `inlineBlobRefsForShare` before upload [src/share.ts:7](), [src/share.ts:19]().

Sources: [src/share.ts:111-122](), [src/share.ts:7](), [src/share.ts:19]()

---

## Cloud Configuration

For details on API key management and team context, see [Cloud Configuration](#7.2).

### `CloudConfig` Class

The `CloudConfig` class is a singleton in `src/globalConfig/cloud.ts`, backed by the global config file (`~/.promptfoo/promptfoo.yaml`) [src/globalConfig/cloud.ts:94-95](). It manages the `apiKey`, `apiHost`, and `appUrl` used for all cloud interactions [src/globalConfig/cloud.ts:73-92]().

**CloudConfig data structure**

```mermaid
classDiagram
    class CloudConfig {
        -configState CloudConfigState
        +isEnabled() bool
        +getApiKey() string
        +getApiHost() string
        +getAppUrl() string
        +validateApiToken(token, host) Promise
        +getCurrentOrganizationId() string
        +setCurrentOrganization(id)
        +getCurrentTeamId(orgId?) string
        +setCurrentTeamId(teamId, orgId?)
    }
    class GlobalConfig {
        id string
        cloud CloudConfigState
    }
    CloudConfig --> GlobalConfig : "reads via readGlobalConfig"
```

Sources: [src/globalConfig/cloud.ts:94-124](), [src/globalConfig/accounts.ts:52-61]()

### Authentication and Teams

Authentication is handled via the `auth` CLI command group [src/commands/auth.ts:55-57](). Users can login via API key or browser [src/commands/auth.ts:85](), [src/commands/auth.ts:110-114](). Team and organization context is managed through `setupTeamContext`, which allows users to select from available teams returned by the cloud API [src/commands/auth.ts:120-207]().

Sources: [src/commands/auth.ts:85](), [src/commands/auth.ts:120-207](), [src/globalConfig/cloud.ts:189-192]()

---

## Model Audit Sharing

For details on how model scanning results are shared, see [Model Audit Sharing](#7.3).

`createShareableModelAuditUrl()` performs an upload of the `ModelAudit` data structure [src/commands/share.ts:44](). Unlike evaluation sharing, it does not use a chunked mechanism as model audit payloads are typically smaller and consolidated. It utilizes `isModelAuditSharingEnabled` to determine if sharing is permitted [src/share.ts:75-89]().

Sources: [src/commands/share.ts:40-53](), [src/share.ts:75-89]()

---

## Telemetry and Analytics

For details on PostHog integration and data anonymization, see [Telemetry and Analytics](#7.4).

The `Telemetry` class records events to help improve the tool [src/telemetry.ts:53](). It uses PostHog for event capture [src/telemetry.ts:139](). The system respects the `PROMPTFOO_DISABLE_TELEMETRY` environment variable and can be completely disabled by users [src/telemetry.ts:19](). User identity is managed via `getUserId()` and `getUserAuthInfo()` to provide context while maintaining privacy [src/globalConfig/accounts.ts:51-73]().

Sources: [src/telemetry.ts:19-40](), [src/telemetry.ts:53-175](), [src/globalConfig/accounts.ts:51-73]()

---

## Cloud API Utilities

`src/util/cloud.ts` provides authenticated wrappers for the Cloud API, ensuring that requests include the correct `Authorization` headers.

| Function | Purpose |
| :--- | :--- |
| `makeRequest(path, method, body)` | Generic authenticated request using `fetchWithProxy` [src/util/cloud.ts:27-43]() |
| `getProviderFromCloud(id)` | Fetches a provider configuration from the cloud by ID [src/util/cloud.ts:51-80]() |
| `checkCloudPermissions(config)` | Validates user permissions for cloud features [src/util/cloud.ts:103]() |
| `getUserTeams()` | Retrieves the list of teams the user belongs to [src/commands/auth.ts:131]() |
| `setupTeamContext()` | Sets the current team/org in `CloudConfig` [src/commands/auth.ts:120-207]() |

Sources: [src/util/cloud.ts:27-43](), [src/util/cloud.ts:51-80](), [src/commands/auth.ts:120-207]()

---

