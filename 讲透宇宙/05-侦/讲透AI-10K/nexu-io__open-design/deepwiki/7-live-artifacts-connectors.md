<!-- source: DeepWiki mcp.deepwiki.com · repo nexu-io/open-design · page 7 Live Artifacts & Connectors · fetched 2026-11-19 -->

# Live Artifacts & Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/browser/browser-open.ts](apps/daemon/src/browser/browser-open.ts)
- [apps/daemon/src/browser/browser-use-diagnostics.ts](apps/daemon/src/browser/browser-use-diagnostics.ts)
- [apps/daemon/src/browser/index.ts](apps/daemon/src/browser/index.ts)
- [apps/daemon/src/connectors/catalog.ts](apps/daemon/src/connectors/catalog.ts)
- [apps/daemon/src/connectors/composio.ts](apps/daemon/src/connectors/composio.ts)
- [apps/daemon/src/connectors/routes.ts](apps/daemon/src/connectors/routes.ts)
- [apps/daemon/src/connectors/service.ts](apps/daemon/src/connectors/service.ts)
- [apps/daemon/src/critique/spawn-inputs.ts](apps/daemon/src/critique/spawn-inputs.ts)
- [apps/daemon/src/cwd-aliases.ts](apps/daemon/src/cwd-aliases.ts)
- [apps/daemon/src/daemon-startup.ts](apps/daemon/src/daemon-startup.ts)
- [apps/daemon/src/orbit-agent-summary.ts](apps/daemon/src/orbit-agent-summary.ts)
- [apps/daemon/src/orbit.ts](apps/daemon/src/orbit.ts)
- [apps/daemon/src/skills.ts](apps/daemon/src/skills.ts)
- [apps/daemon/src/tools/connectors.ts](apps/daemon/src/tools/connectors.ts)
- [apps/daemon/tests/browser-open.test.ts](apps/daemon/tests/browser-open.test.ts)
- [apps/daemon/tests/browser-use-diagnostics.test.ts](apps/daemon/tests/browser-use-diagnostics.test.ts)
- [apps/daemon/tests/composio-config.test.ts](apps/daemon/tests/composio-config.test.ts)
- [apps/daemon/tests/connectors-routes.test.ts](apps/daemon/tests/connectors-routes.test.ts)
- [apps/daemon/tests/connectors-service.test.ts](apps/daemon/tests/connectors-service.test.ts)
- [apps/daemon/tests/critique-spawn-inputs.test.ts](apps/daemon/tests/critique-spawn-inputs.test.ts)
- [apps/daemon/tests/cwd-aliases.test.ts](apps/daemon/tests/cwd-aliases.test.ts)
- [apps/daemon/tests/daemon-startup.test.ts](apps/daemon/tests/daemon-startup.test.ts)
- [apps/daemon/tests/orbit-agent-summary.test.ts](apps/daemon/tests/orbit-agent-summary.test.ts)
- [apps/daemon/tests/orbit.test.ts](apps/daemon/tests/orbit.test.ts)
- [apps/daemon/tests/skills.test.ts](apps/daemon/tests/skills.test.ts)
- [apps/web/src/components/ConnectorsBrowser.tsx](apps/web/src/components/ConnectorsBrowser.tsx)
- [apps/web/src/components/MemorySection.tsx](apps/web/src/components/MemorySection.tsx)
- [apps/web/src/providers/registry.ts](apps/web/src/providers/registry.ts)
- [apps/web/src/styles/viewer/library.css](apps/web/src/styles/viewer/library.css)
- [apps/web/src/styles/viewer/plugin-rail.css](apps/web/src/styles/viewer/plugin-rail.css)
- [apps/web/tests/components/ChatComposer.slash-popover-layout.test.tsx](apps/web/tests/components/ChatComposer.slash-popover-layout.test.tsx)
- [apps/web/tests/components/ConnectorsBrowser.test.tsx](apps/web/tests/components/ConnectorsBrowser.test.tsx)
- [apps/web/tests/components/EntryView.test.ts](apps/web/tests/components/EntryView.test.ts)
- [apps/web/tests/components/MemorySection.test.tsx](apps/web/tests/components/MemorySection.test.tsx)
- [apps/web/tests/components/SettingsDialog.orbit.test.tsx](apps/web/tests/components/SettingsDialog.orbit.test.tsx)
- [apps/web/tests/hooks/useBrandReadyPrompt.test.tsx](apps/web/tests/hooks/useBrandReadyPrompt.test.tsx)
- [apps/web/tests/providers/registry.test.ts](apps/web/tests/providers/registry.test.ts)
- [apps/web/tests/setup/jsdom-lexical.ts](apps/web/tests/setup/jsdom-lexical.ts)
- [apps/web/vitest.config.ts](apps/web/vitest.config.ts)
- [docs/critique-theater.md](docs/critique-theater.md)
- [packages/contracts/src/api/connectors.ts](packages/contracts/src/api/connectors.ts)
- [packages/contracts/src/examples.ts](packages/contracts/src/examples.ts)
- [skills/agent-browser/SKILL.md](skills/agent-browser/SKILL.md)

</details>



Live Artifacts represent the data-backed evolution of the Open Design artifact system. While standard artifacts are static code snapshots, **Live Artifacts** are persistent, dynamic entities that refresh their content over time using external data sources. This subsystem is powered by the **Connectors** framework, allowing agents and background workers to securely interact with third-party APIs (GitHub, Linear, Notion, Slack, etc.) and populate designs with real-world data.

For technical details, see the child pages:
- [Live Artifact Runtime](#7.1) — apps/daemon/src/live-artifacts/
- [Connectors System](#7.2) — apps/daemon/src/connectors/
- [Orbit — Daily Activity Digests](#7.3) — apps/daemon/src/orbit.ts

---

## Live Artifacts vs. Static Artifacts

Live Artifacts differ fundamentally from static artifacts across persistence, execution, and data flow:

| Feature | Static Artifact | Live Artifact |
|---|---|---|
| **Persistence** | Tied to a specific generation message or turn | Independent, persistent entity stored in the project |
| **Data Source** | Hardcoded in prompt or files | Dynamic; powered by Connectors that fetch real data |
| **Lifecycle** | Generated once and fixed | Periodic or manual refreshes update content |
| **UI Component** | Rendered via usual `FileViewer` components | Rendered with a specialized `LiveArtifactViewer` UI |

Metadata for these artifacts is persisted in the daemon's storage layer and fetched via registry calls like `fetchLiveArtifacts` [apps/web/src/providers/registry.ts:34]().

Sources: [apps/web/src/providers/registry.ts:70-85](), [apps/web/tests/providers/registry.test.ts:32-35]()

---

## System Architecture: Natural Language Space to Code Entity Space

The Live Artifacts subsystem bridges natural language agent commands with daemon-side data stores, refresh workers, and web frontend renderers.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Agent["AgentClaudeCodex"]
        SkillMarkdown["SKILL.md"]
    end

    subgraph "CodeEntitySpace"
        LiveArtifactStore["LiveArtifactStore (apps/daemon/src/live-artifacts/store.ts)"]
        RefreshService["RefreshService (apps/daemon/src/live-artifacts/refresh-service.ts)"]
        LiveArtifactRoutes["LiveArtifactRoutes (apps/daemon/src/live-artifacts/routes.ts)"]
        LiveArtifactViewer["LiveArtifactViewer (apps/web/src/components/FileViewer.tsx)"]
    end

    Agent -->|"Invokes skill with `live-artifact` mode"| SkillMarkdown["SKILL.md (design-templates/live-artifact)"]
    SkillMarkdown -->|"Calls HTTP POST /api/live-artifacts"| LiveArtifactRoutes
    LiveArtifactRoutes -->|"Persists LiveArtifact (type `LiveArtifact`)"| LiveArtifactStore
    RefreshService -->|"Triggers background update"| LiveArtifactStore
    LiveArtifactStore -->|"Emits SSE event `live_artifact_refresh`"| LiveArtifactViewer
```

Sources: [apps/web/src/providers/registry.ts:70-85](), [apps/daemon/tests/connectors-routes.test.ts:1-10](), [apps/daemon/src/skills.ts:71](), [apps/daemon/src/daemon-startup.ts:1-10]()

---

## Live Artifact Refresh Lifecycle

Live Artifacts maintain a lifecycle governed by the daemon's background services:
- **Creation**: Agents initialize live artifacts using the `live-artifact` skill schema [apps/daemon/tests/skills.test.ts:36]().
- **Scheduled & Manual Refreshes**: The `RefreshService` periodically updates artifact payloads or responds to ad-hoc user triggers.
- **Locking & Concurrency**: Locks prevent overlapping refresh cycles for the same artifact ID.
- **Event Broadcasting**: Successful refreshes emit Server-Sent Events (`live_artifact_refresh`), prompting `LiveArtifactViewer` to reload the UI.

Sources: [apps/web/src/providers/registry.ts:70-85](), [apps/daemon/src/connectors/service.ts:1-25]()

---

## Connectors System Overview

Connectors provide the integration layer between Live Artifacts and external SaaS providers.

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        ConnectorCatalog["ConnectorCatalog (apps/daemon/src/connectors/catalog.ts)"]
        ConnectorService["ConnectorService (apps/daemon/src/connectors/service.ts)"]
        ComposioIntegration["ComposioIntegration (apps/daemon/src/connectors/composio.ts)"]
        ConnectorRoutes["ConnectorRoutes (apps/daemon/src/connectors/routes.ts)"]
        ConnectorsBrowserUI["ConnectorsBrowser (apps/web/src/components/ConnectorsBrowser.tsx)"]
    end

    subgraph "ExternalSpace"
        OAuthProviders["OAuth Providers (e.g., GitHub, Notion)"]
        ThirdPartyAPIs["Third-Party APIs"]
    end

    ConnectorsBrowserUI -->|"Calls /api/connectors/*"| ConnectorRoutes
    ConnectorRoutes -->|"Uses `connectorService`"| ConnectorService
    ConnectorService -->|"Reads definitions from"| ConnectorCatalog
    ConnectorService -->|"Manages OAuth via"| ComposioIntegration
    ComposioIntegration -->|"Authorizes with"| OAuthProviders
    ConnectorService -->|"Executes tools against"| ThirdPartyAPIs
```

- **Catalog Definitions**: Declarative capabilities, required scopes, and tool lists are defined in `apps/daemon/src/connectors/catalog.ts` [apps/daemon/src/connectors/catalog.ts:1-20]().
- **Composio OAuth Integration**: Secure token acquisition and session bridging are handled by `apps/daemon/src/connectors/composio.ts` [apps/daemon/src/connectors/composio.ts:1-20]() and `apps/daemon/src/connectors/service.ts` [apps/daemon/src/connectors/service.ts:1-30]().
- **Tool Safety Model**: Operations are categorized by risk level (`read`, `write`, `destructive`) and enforced by `checkConnectorAccess` [apps/daemon/src/connectors/routes.ts:5]().

Sources: [apps/daemon/src/connectors/catalog.ts:1-20](), [apps/daemon/src/connectors/composio.ts:1-20](), [apps/daemon/src/connectors/service.ts:1-30](), [apps/daemon/src/connectors/routes.ts:5]()

---

## Connectors in the UI

The `ConnectorsBrowser` component provides user-facing management for third-party integrations:
- Lists available and connected integrations, exposing counts and tool previews [apps/web/src/components/ConnectorsBrowser.tsx:39-65]().
- Manages pending OAuth workflows and cancellation handlers via session storage (`od-connectors-authorization-pending`) [apps/web/src/components/ConnectorsBrowser.tsx:37-45]().
- Broadcasts updates across components via `notifyConnectorsChanged` [apps/web/src/components/ConnectorsBrowser.tsx:30-35]().

Sources: [apps/web/src/components/ConnectorsBrowser.tsx:11-45](), [apps/web/src/components/ConnectorsBrowser.tsx:72-97]()

---

## Orbit — Daily Activity Digests

Orbit builds on top of Connectors to aggregate daily user activity across integrated platforms:
- **Run Handler**: Processes items from GitHub, Linear, Slack, and Notion [apps/daemon/src/orbit.ts:1-40]().
- **Templates**: Formats reports using domain-specific layouts like `orbit-general`, `orbit-gmail`, or `orbit-linear` [apps/web/tests/components/SettingsDialog.orbit.test.tsx:57-86]().
- **Scheduling**: Automatically executes background tasks (defaulting to 08:00 local time) configured through the `SettingsDialog` Orbit tab [apps/web/tests/components/SettingsDialog.orbit.test.tsx:38-42]().

Sources: [apps/web/src/components/MemorySection.tsx:116-125](), [apps/daemon/src/orbit.ts:1-40](), [apps/web/tests/components/SettingsDialog.orbit.test.tsx:38-42](), [apps/web/tests/components/SettingsDialog.orbit.test.tsx:57-86]()

---

## Child Pages

For deep implementation details, consult the following child pages:
- [Live Artifact Runtime](#7.1)
- [Connectors System](#7.2)
- [Orbit — Daily Activity Digests](#7.3)

---

