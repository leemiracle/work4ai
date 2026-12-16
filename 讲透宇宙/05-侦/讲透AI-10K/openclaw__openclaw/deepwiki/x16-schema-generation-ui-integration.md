<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · extra page Schema Generation & UI Integration · fetched 2026-11-19 -->

# Schema Generation & UI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/knip-dynamic-consumers.mjs](config/knip-dynamic-consumers.mjs)
- [config/knip-vite-consumers.mjs](config/knip-vite-consumers.mjs)
- [config/knip.all-exports.config.ts](config/knip.all-exports.config.ts)
- [config/knip.config.ts](config/knip.config.ts)
- [config/knip.scripts-exports.config.ts](config/knip.scripts-exports.config.ts)
- [config/test-lines-allocations/ci-node-child-diagnostic-selection.txt](config/test-lines-allocations/ci-node-child-diagnostic-selection.txt)
- [config/test-lines-allocations/ci-node-lineage-dynamic-consumers.txt](config/test-lines-allocations/ci-node-lineage-dynamic-consumers.txt)
- [config/test-lines-allocations/config-scoped-schema-identity.txt](config/test-lines-allocations/config-scoped-schema-identity.txt)
- [config/test-lines-allocations/config-tier-producer-cut.txt](config/test-lines-allocations/config-tier-producer-cut.txt)
- [config/test-lines-allocations/progressive-settings-lists.txt](config/test-lines-allocations/progressive-settings-lists.txt)
- [extensions/discord/src/monitor/message-handler.context-history.test.ts](extensions/discord/src/monitor/message-handler.context-history.test.ts)
- [extensions/discord/src/monitor/message-handler.preflight.test-helpers.ts](extensions/discord/src/monitor/message-handler.preflight.test-helpers.ts)
- [extensions/discord/src/monitor/message-handler.process.test-harness.ts](extensions/discord/src/monitor/message-handler.process.test-harness.ts)
- [extensions/discord/src/monitor/message-handler.process.test-helpers.ts](extensions/discord/src/monitor/message-handler.process.test-helpers.ts)
- [extensions/discord/src/monitor/message-handler.routing-preflight.test.ts](extensions/discord/src/monitor/message-handler.routing-preflight.test.ts)
- [extensions/qa-lab/src/live-transports/matrix/substrate/client.ts](extensions/qa-lab/src/live-transports/matrix/substrate/client.ts)
- [extensions/qa-lab/src/live-transports/matrix/substrate/harness.runtime-internals.ts](extensions/qa-lab/src/live-transports/matrix/substrate/harness.runtime-internals.ts)
- [extensions/qa-lab/src/live-transports/matrix/substrate/recording-proxy.ts](extensions/qa-lab/src/live-transports/matrix/substrate/recording-proxy.ts)
- [extensions/synology-chat/src/webhook-handler.ts](extensions/synology-chat/src/webhook-handler.ts)
- [scripts/build-control-ui-projection-fixture.mts](scripts/build-control-ui-projection-fixture.mts)
- [scripts/generate-static-validators.mts](scripts/generate-static-validators.mts)
- [scripts/lib/node-diagnostic-report.mts](scripts/lib/node-diagnostic-report.mts)
- [scripts/perf/github-base-refresh-measure.ts](scripts/perf/github-base-refresh-measure.ts)
- [src/agents/command/shared-types.ts](src/agents/command/shared-types.ts)
- [src/agents/embedded-agent-runner/run/params.ts](src/agents/embedded-agent-runner/run/params.ts)
- [src/agents/embedded-agent-subscribe.e2e-harness.ts](src/agents/embedded-agent-subscribe.e2e-harness.ts)
- [src/agents/provider-transport-fetch.test-harness.ts](src/agents/provider-transport-fetch.test-harness.ts)
- [src/agents/subagents/registry/subagent-control-session.ts](src/agents/subagents/registry/subagent-control-session.ts)
- [src/cli/cli-process-child.test-helpers.test.ts](src/cli/cli-process-child.test-helpers.test.ts)
- [src/cli/cli-process-child.test-helpers.ts](src/cli/cli-process-child.test-helpers.ts)
- [src/gateway/server-methods/presence-location-validator.generated.d.ts](src/gateway/server-methods/presence-location-validator.generated.d.ts)
- [src/gateway/session-lifecycle-state.test-support.ts](src/gateway/session-lifecycle-state.test-support.ts)
- [src/gateway/worker-environments/local-workspace-inventory.test.ts](src/gateway/worker-environments/local-workspace-inventory.test.ts)
- [src/gateway/worker-environments/local-workspace-inventory.ts](src/gateway/worker-environments/local-workspace-inventory.ts)
- [test/plugins/session-share-filters.integration.test.ts](test/plugins/session-share-filters.integration.test.ts)
- [test/plugins/session-share.test-support.ts](test/plugins/session-share.test-support.ts)
- [test/scripts/check-deadcode-exports.test.ts](test/scripts/check-deadcode-exports.test.ts)
- [ui/src/app/theme-catalog.ts](ui/src/app/theme-catalog.ts)
- [ui/src/components/config-form.render.tsx](ui/src/components/config-form.render.tsx)
- [ui/src/components/config-form.shared.ts](ui/src/components/config-form.shared.ts)
- [ui/src/components/link-reader-hovercard-prefetch.test.ts](ui/src/components/link-reader-hovercard-prefetch.test.ts)
- [ui/src/components/link-reader-metadata.ts](ui/src/components/link-reader-metadata.ts)
- [ui/src/components/link-reader-mutations.test.ts](ui/src/components/link-reader-mutations.test.ts)
- [ui/src/components/link-reader-mutations.ts](ui/src/components/link-reader-mutations.ts)
- [ui/src/e2e/config-form.real-gateway.e2e.test.ts](ui/src/e2e/config-form.real-gateway.e2e.test.ts)
- [ui/src/i18n/plugin-bundle-loading.test.ts](ui/src/i18n/plugin-bundle-loading.test.ts)
- [ui/src/lib/reactive/progressive-list.test.tsx](ui/src/lib/reactive/progressive-list.test.tsx)
- [ui/src/lib/reactive/progressive-list.ts](ui/src/lib/reactive/progressive-list.ts)
- [ui/src/pages/config/config-page-catalog.test-support.ts](ui/src/pages/config/config-page-catalog.test-support.ts)
- [ui/src/pages/config/config-page-models.ts](ui/src/pages/config/config-page-models.ts)
- [ui/src/pages/config/config-page-state.ts](ui/src/pages/config/config-page-state.ts)
- [ui/src/pages/config/config-page.appearance-catalogs.test.ts](ui/src/pages/config/config-page.appearance-catalogs.test.ts)
- [ui/src/pages/config/config-page.custom-theme.test.ts](ui/src/pages/config/config-page.custom-theme.test.ts)
- [ui/src/pages/config/config-page.schema-read.test.ts](ui/src/pages/config/config-page.schema-read.test.ts)
- [ui/src/pages/config/config-page.session-observer.test.ts](ui/src/pages/config/config-page.session-observer.test.ts)
- [ui/src/pages/config/config-page.test-support.ts](ui/src/pages/config/config-page.test-support.ts)
- [ui/src/pages/config/config-page.test.ts](ui/src/pages/config/config-page.test.ts)
- [ui/src/pages/config/config-page.tsx](ui/src/pages/config/config-page.tsx)
- [ui/src/pages/config/config-view.test-support.tsx](ui/src/pages/config/config-view.test-support.tsx)
- [ui/src/pages/config/custom-theme-import-owner.ts](ui/src/pages/config/custom-theme-import-owner.ts)
- [ui/src/pages/config/media-device-discovery.ts](ui/src/pages/config/media-device-discovery.ts)
- [ui/src/pages/config/session-sources.tsx](ui/src/pages/config/session-sources.tsx)
- [ui/src/pages/config/updates-actions.test.tsx](ui/src/pages/config/updates-actions.test.tsx)
- [ui/src/pages/config/updates-page.confirmation.test.ts](ui/src/pages/config/updates-page.confirmation.test.ts)
- [ui/src/pages/config/updates-page.tsx](ui/src/pages/config/updates-page.tsx)
- [ui/src/pages/config/updates-types.ts](ui/src/pages/config/updates-types.ts)
- [ui/src/pages/config/updates.test-support.ts](ui/src/pages/config/updates.test-support.ts)
- [ui/src/pages/config/updates.test.ts](ui/src/pages/config/updates.test.ts)
- [ui/src/pages/config/updates.tsx](ui/src/pages/config/updates.tsx)
- [ui/src/pages/config/view-appearance-preferences.tsx](ui/src/pages/config/view-appearance-preferences.tsx)
- [ui/src/pages/config/view-appearance-typography.tsx](ui/src/pages/config/view-appearance-typography.tsx)
- [ui/src/pages/config/view-appearance.browser.test.tsx](ui/src/pages/config/view-appearance.browser.test.tsx)
- [ui/src/pages/config/view-appearance.tsx](ui/src/pages/config/view-appearance.tsx)
- [ui/src/pages/config/view-diff.ts](ui/src/pages/config/view-diff.ts)
- [ui/src/pages/config/view-raw-secrets.ts](ui/src/pages/config/view-raw-secrets.ts)
- [ui/src/pages/config/view-raw.browser.test.tsx](ui/src/pages/config/view-raw.browser.test.tsx)
- [ui/src/pages/config/view-state.ts](ui/src/pages/config/view-state.ts)
- [ui/src/pages/config/view-types.ts](ui/src/pages/config/view-types.ts)
- [ui/src/pages/config/view.config-read.browser.test.tsx](ui/src/pages/config/view.config-read.browser.test.tsx)
- [ui/src/pages/config/view.tsx](ui/src/pages/config/view.tsx)
- [ui/src/test-helpers/control-ui-projection-fixture-contract.ts](ui/src/test-helpers/control-ui-projection-fixture-contract.ts)
- [ui/src/test-helpers/control-ui-projection-fixture.tsx](ui/src/test-helpers/control-ui-projection-fixture.tsx)
- [ui/src/test-helpers/control-ui-projection-resource-probe.ts](ui/src/test-helpers/control-ui-projection-resource-probe.ts)

</details>



## Purpose & Scope
This page explains how configuration schemas are built, cached, merged with plugin schemas, and consumed by Control UI dynamic forms. The system transforms static definitions and JSON schemas into interactive forms with rich metadata for validation, visual rendering, and section grouping `[ui/src/pages/config/view.tsx:40-45]()`.

---

## 1. Schema Generation Pipeline

OpenClaw uses a multi-stage pipeline to convert runtime schemas into structured metadata. This pipeline bridges the gap between static code definitions and the dynamic JSON-based configuration required by the frontend `[ui/src/pages/config/view.tsx:40-45]()`.

### Architecture & Code Entity Mapping

The following diagram bridges natural language configuration concepts to their concrete code entities within the OpenClaw codebase.

Title: Schema Generation Pipeline Code Entity Map
```mermaid
graph TD
    subgraph "DefinitionSpace"
        OpenClawSchema["src/config/zod-schema.root-shape.ts"]
        FieldHelp["src/config/schema.help.runtime.ts"]
        FieldLabels["src/config/schema.labels.ts"]
    end

    subgraph "ProcessingSpace"
        ConfigViewState["ui/src/pages/config/view-state.ts"]
        ConfigSchemaAnalysis["ui/src/pages/config/view.tsx::getConfigSchemaAnalysis"]
    end

    subgraph "OutputSpace"
        ConfigPage["ui/src/pages/config/config-page.tsx"]
        ConfigForm["ui/src/pages/config/view.tsx::Config"]
        ServerPrefs["ui/src/pages/config/config-page-state.ts::createConfigPage"]
    end

    OpenClawSchema --> ConfigPage
    FieldHelp --> ConfigPage
    FieldLabels --> ConfigPage
    
    ConfigPage --> ConfigViewState
    ConfigViewState --> ConfigSchemaAnalysis
    ConfigSchemaAnalysis --> ConfigForm
    ConfigPage --> ServerPrefs
```

Sources: `[ui/src/pages/config/view.tsx:40-45]()`, `[ui/src/pages/config/config-page.tsx:47-69]()`, `[ui/src/pages/config/config-page-state.ts:73-77]`, `[ui/src/pages/config/view-state.ts:1-1]()`

---

## 2. JSON Schema, Validation & Caching

The core configuration is defined using Zod for runtime validation and strict object enforcement. To ensure performance and cross-platform compatibility, OpenClaw utilizes generated schema analyzers and validation helpers `[ui/src/pages/config/view.tsx:40-45]()`.

### Base Schema & Field Metadata
- **Schema Analysis**: The UI processes raw schemas via `asConfigSchema` and `getConfigSchemaAnalysis` to filter unsupported paths, validate property shapes, and organize sections `[ui/src/pages/config/view.tsx:40-45]()`.
- **Validation Fallbacks**: Plain issues and schema parsing errors are captured and rendered safely through error boundaries `[ui/src/pages/config/view.tsx:56-56]()`.

### UI State Management
The Control UI manages configuration state through state holders and page coordinators:
- **Page State**: `createConfigPage` coordinates page-local drafts, reactive signals for revision counting, and gateway state integration `[ui/src/pages/config/config-page-state.ts:73-95]()`.
- **View Options**: The configuration view properties are structured in `ConfigViewOptions` and `ConfigProps` to cleanly separate async data bindings from presentational components `[ui/src/pages/config/view-types.ts:31-112]()`.

Sources: `[ui/src/pages/config/view.tsx:40-45]()`, `[ui/src/pages/config/config-page-state.ts:73-95]()`, `[ui/src/pages/config/view-types.ts:31-112]()`

---

## 3. Plugin & Channel Schema Merging

Plugins and channels extend the global configuration by providing schemas via manifests and metadata bundles. These are merged into the master schema during startup and route loading cycles `[ui/src/pages/config/view.tsx:90-117]()`.

### Channel and Plugin Schema Integration

Title: Plugin and Channel Schema Merging Code Entity Map
```mermaid
graph TD
    subgraph "ManifestSpace"
        PluginManifest["ui/src/pages/config/config-page-state.ts::sessionSourcePlugins"]
        ChannelConfigs["ui/src/pages/config/view.tsx::getChannelConfigGroups"]
    end

    subgraph "MergePipeline"
        RegistryLoader["ui/src/pages/config/config-page-state.ts::createConfigPage"]
        SchemaMerger["ui/src/pages/config/view.tsx::getConfigSchemaAnalysis"]
    end

    subgraph "RuntimeClient"
        LookupRPC["ui/src/pages/config/config-page.tsx::preloadConfigPage"]
        ControlUiForm["ui/src/pages/config/view.tsx::Config"]
    end

    PluginManifest --> RegistryLoader
    ChannelConfigs --> RegistryLoader
    RegistryLoader --> SchemaMerger
    SchemaMerger --> LookupRPC
    LookupRPC --> ControlUiForm
```

Sources: `[ui/src/pages/config/config-page-state.ts:73-77]`, `[ui/src/pages/config/view.tsx:90-117]`, `[ui/src/pages/config/config-page.tsx:47-69]()`, `[ui/src/pages/config/config-page-state.ts:120-139]()`

---

## 4. Control UI Dynamic Forms & UI Hints

Schema processing handles UI hint integration, splitting complex channel properties into selectable groups and rendering dynamic inputs `[ui/src/pages/config/view.tsx:90-129]()`.
- **Editor Inputs**: The `Config` component computes `editorInputs` to isolate channel groups, setup wizards, and curated configuration leaves `[ui/src/pages/config/view.tsx:90-129]()`.
- **Dynamic Rendering**: General configuration forms adapt to active sections and subsections, supporting both structured form inputs and raw view toggles `[ui/src/pages/config/view.tsx:130-167]()`.

Sources: `[ui/src/pages/config/view.tsx:90-129]()`, `[ui/src/pages/config/view.tsx:130-167]()`

---

## 5. Summary of Key Entities

| Entity | Role | Location |
| :--- | :--- | :--- |
| `createConfigPage` | Coordinates page-local drafts, routing, and reactive stores | `[ui/src/pages/config/config-page-state.ts:73]()` |
| `Config` | Primary Solid component rendering settings sections and dynamic forms | `[ui/src/pages/config/view.tsx:55]()` |
| `getConfigSchemaAnalysis` | Analyzes schema shapes, filtering unsupported paths and section rules | `[ui/src/pages/config/view.tsx:43]()` |
| `ConfigProps` | Composite type contract defining view options and configuration properties | `[ui/src/pages/config/view-types.ts:112]()` |
| `preloadConfigPage` | Preloads lazy chunks for specific configuration page IDs and sections | `[ui/src/pages/config/config-page.tsx:47]()` |

Sources: `[ui/src/pages/config/config-page-state.ts:73]()`, `[ui/src/pages/config/view.tsx:55]()`, `[ui/src/pages/config/view.tsx:43]()`, `[ui/src/pages/config/view-types.ts:112]()`, `[ui/src/pages/config/config-page.tsx:47]()`

---

